"""The voice model of narrate.py: Chatterbox Turbo (MIT) in PyTorch, for a CPU with bfloat16.

Two networks work one after the other:

1. ``Reader``, a language model (GPT-2 medium), reads a text and writes speech tokens, 25 per second.
   It has heard a sample of the narrator, so intonation, pace and pauses follow that sample.
2. ``Sound`` turns the speech tokens into sound in the voice of the same sample.

The published ONNX files give the same result, but many texts at once in PyTorch are about ten times
faster. The code of the second network comes from the package chatterbox-tts, which is only unpacked:
its own requirements are not needed (see narrator-models.sh).
"""
from __future__ import annotations

import sys
import types
from pathlib import Path

import numpy as np
import torch
import torch.nn.functional as F
from safetensors.torch import load_file

START, STOP, SILENCE = 6561, 6562, 4299              # speech tokens
STRIP, STRIPS = 450, 6                               # speech tokens (25 per second) in one strip, strips in one run
WIDTH, LAYERS, HEADS = 1024, 24, 16
TEMPERATURE, TOP_P, TOP_K, REPEAT = 0.7, 0.95, 1000, 1.2


class Reader:
    """Text to speech tokens."""

    def __init__(self, folder: Path, conditions: np.ndarray):
        from tokenizers import Tokenizer
        self.text_ids = Tokenizer.from_file(str(folder / "tokenizer.json"))
        w = load_file(folder / "t3_turbo_v1.safetensors")
        half = lambda k: w[k].to(torch.bfloat16)                                                 # noqa: E731
        pair = lambda n, turn=False: ((half(n + ".weight").T if turn else half(n + ".weight")).contiguous(), half(n + ".bias"))   # noqa: E731
        self.text, self.speech, self.place = w["text_emb.weight"], w["speech_emb.weight"], w["tfmr.wpe.weight"]
        self.head, self.norm = pair("speech_head"), pair("tfmr.ln_f")
        self.layers = [[pair(f"tfmr.h.{i}.{n}", turn) for n, turn in (
            ("ln_1", False), ("attn.c_attn", True), ("attn.c_proj", True), ("ln_2", False), ("mlp.c_fc", True), ("mlp.c_proj", True))]
            for i in range(LAYERS)]
        self.conditions = torch.as_tensor(conditions)[0]

    def _step(self, x, at, mask, keys, values):
        """Next-token scores. ``at``: place in the cache where x (batch, time, width) goes."""
        b, t, _ = x.shape
        end = at + t
        for k, v, (n1, qkv, out, n2, up, down) in zip(keys, values, self.layers):
            q, kk, vv = F.linear(F.layer_norm(x, (WIDTH,), *n1), *qkv).view(b, t, 3, HEADS, -1).transpose(1, 3).unbind(2)
            k[:, :, at:end], v[:, :, at:end] = kk, vv
            a = F.scaled_dot_product_attention(q, k[:, :, :end], v[:, :, :end], attn_mask=mask)
            x = x + F.linear(a.transpose(1, 2).reshape(b, t, WIDTH), *out)
            x = x + F.linear(F.gelu(F.linear(F.layer_norm(x, (WIDTH,), *n2), *up), approximate="tanh"), *down)
        return F.linear(F.layer_norm(x[:, -1:], (WIDTH,), *self.norm), *self.head)[:, 0].float()

    @torch.inference_mode()
    def read(self, texts: list[str], seeds: list[int]) -> list[np.ndarray | None]:
        """One take of every text. None: the model found no end."""
        ids, c = [self.text_ids.encode(t).ids for t in texts], self.conditions
        b, n = len(ids), max(map(len, ids)) + len(c) + 1
        limit = [10 * len(t) + 50 for t in ids]              # a take has 6 to 8 speech tokens for a text token
        most = max(limit)
        x, place = torch.zeros(b, n, WIDTH), torch.zeros(b, n, dtype=torch.long)
        used = torch.zeros(b, n + most, dtype=torch.bool)
        used[:, n:] = True
        for i, t in enumerate(ids):                          # shorter texts start later
            m = len(c) + len(t) + 1
            x[i, n - m:] = torch.cat([c, self.text[torch.tensor(t)], self.speech[START:START + 1]])
            place[i, n - m:], used[i, n - m:] = torch.arange(m), True
        rng = [np.random.default_rng(s) for s in seeds]
        keys = [torch.zeros(b, HEADS, n + most, WIDTH // HEADS, dtype=torch.bfloat16) for _ in self.layers]
        values = [torch.zeros_like(k) for k in keys]
        mask = (torch.ones(n, n, dtype=torch.bool).tril()[None] & used[:, None, :n]) | torch.eye(n, dtype=torch.bool)[None]
        score = self._step((x + self.place[place]).to(torch.bfloat16), 0, mask[:, None], keys, values)
        place = place[:, -1] + 1
        said, done, rows = [[] for _ in ids], [None] * b, list(range(b))
        seen = torch.zeros(b, STOP + 1, dtype=torch.bool)
        seen[:, START] = True
        for i in range(most):
            score = torch.where(seen, torch.where(score < 0, score * REPEAT, score / REPEAT), score) / TEMPERATURE
            top, token = score.topk(TOP_K)
            p, token = top.softmax(-1).double().numpy(), token.numpy()
            new = []
            for r, k in enumerate(rows):
                m = int(np.searchsorted(np.cumsum(p[r]), TOP_P)) + 1
                new.append(STOP if len(said[k]) >= limit[k] or done[k] is not None else
                           int(token[r, rng[k].choice(m, p=p[r, :m] / p[r, :m].sum())]))
                if new[-1] != STOP:
                    said[k].append(new[-1])
                elif len(said[k]) < limit[k] and done[k] is None:
                    done[k] = np.array(said[k])
            alive = [r for r, t in enumerate(new) if t != STOP]
            if not alive:
                break
            if len(alive) <= 0.75 * len(rows):               # forget the finished texts
                rows, new = [rows[r] for r in alive], [new[r] for r in alive]
                for cache in (keys, values):                 # one at a time: they are big
                    for j in range(LAYERS):
                        cache[j] = cache[j][alive]
                used, place, seen = used[alive], place[alive], seen[alive]
            t = torch.tensor(new)
            seen[torch.arange(len(rows)), t] = True
            score = self._step((self.speech[t] + self.place[place])[:, None].to(torch.bfloat16), n + i,
                               used[:, None, None, :n + i + 1], keys, values)
            place = place + 1
        return done


def _parts(code: Path):
    """The network classes of the unpacked package, without its other requirements."""
    sys.path.append(str(code))
    for name in ("chatterbox", "chatterbox.models", "chatterbox.models.s3gen"):
        m = types.ModuleType(name)
        m.__path__ = [str(code / name.replace(".", "/"))]
        sys.modules[name] = m
    from chatterbox.models.s3gen import flow_matching
    from chatterbox.models.s3gen.configs import CFM_PARAMS
    from chatterbox.models.s3gen.decoder import ConditionalDecoder
    from chatterbox.models.s3gen.f0_predictor import ConvRNNF0Predictor
    from chatterbox.models.s3gen.flow import CausalMaskedDiffWithXvec
    from chatterbox.models.s3gen.hifigan import HiFTGenerator
    from chatterbox.models.s3gen.transformer.upsample_encoder import UpsampleConformerEncoder
    flow_matching.tqdm, flow_matching.print = (lambda x, **_: x), (lambda *_: None)
    # The numbers are those of chatterbox/models/s3gen/s3gen.py (version 0.1.7).
    encoder = UpsampleConformerEncoder(
        output_size=512, attention_heads=8, linear_units=2048, num_blocks=6, dropout_rate=0.1, positional_dropout_rate=0.1,
        attention_dropout_rate=0.1, normalize_before=True, input_layer="linear", pos_enc_layer_type="rel_pos_espnet",
        selfattention_layer_type="rel_selfattn", input_size=512, use_cnn_module=False, macaron_style=False)
    estimator = ConditionalDecoder(
        in_channels=320, out_channels=80, causal=True, channels=[256], dropout=0.0, attention_head_dim=64, n_blocks=4,
        num_mid_blocks=12, num_heads=8, act_fn="gelu", meanflow=True)
    flow = CausalMaskedDiffWithXvec(encoder=encoder, decoder=flow_matching.CausalConditionalCFM(
        spk_emb_dim=80, cfm_params=CFM_PARAMS, estimator=estimator))
    vocoder = HiFTGenerator(
        sampling_rate=24000, upsample_rates=[8, 5, 3], upsample_kernel_sizes=[16, 11, 7],
        source_resblock_kernel_sizes=[7, 7, 11], source_resblock_dilation_sizes=[[1, 3, 5]] * 3, f0_predictor=ConvRNNF0Predictor())
    return flow, vocoder


class Sound:
    """Speech tokens to sound."""

    def __init__(self, folder: Path, voice: dict[str, np.ndarray]):
        self.flow, self.vocoder = _parts(folder / "code")
        w = load_file(folder / "s3gen_meanflow.safetensors")
        for net, name in ((self.flow, "flow."), (self.vocoder, "mel2wav.")):
            net.load_state_dict({k.removeprefix(name): v for k, v in w.items() if k.startswith(name)})
            net.eval()
        for m in self.vocoder.modules():
            if torch.nn.utils.parametrize.is_parametrized(m, "weight"):
                torch.nn.utils.parametrize.remove_parametrizations(m, "weight")
        self.voice = {k: torch.as_tensor(voice[k]) for k in ("tokens", "speaker", "features")}

    def clips(self, takes: list[np.ndarray]) -> list[np.ndarray]:
        """The sound of every take, 24 kHz. Short takes go in one strip, because every strip costs
        10 s more: the voice sample goes in first."""
        takes = [np.concatenate([t, np.full(3, SILENCE)]) for t in takes]
        strips: list[list[int]] = []
        for i in sorted(range(len(takes)), key=lambda i: -len(takes[i])):
            home = next((g for g in strips if sum(len(takes[k]) for k in g) + len(takes[i]) <= STRIP), None)
            if home is None:
                strips.append(home := [])
            home.append(i)
        waves = together([np.concatenate([takes[i] for i in g]) for g in strips], len, STRIPS, self._strips)
        out = [None] * len(takes)
        for g, wave in zip(strips, waves):
            at = np.cumsum([0] + [len(takes[i]) for i in g]) * (len(wave) / sum(len(takes[i]) for i in g))
            for i, p, q in zip(g, at, at[1:]):
                out[i] = wave[int(p):int(q)]
        return out

    @torch.inference_mode()
    def _strips(self, strips: list[np.ndarray]) -> list[np.ndarray]:
        x = torch.full((len(strips), max(map(len, strips))), SILENCE)
        for i, t in enumerate(strips):
            x[i, :len(t)] = torch.as_tensor(t)
        noise = torch.randn(len(strips), 80, 2 * x.shape[1], generator=torch.Generator().manual_seed(0))
        with torch.autocast("cpu", torch.bfloat16):
            mel, _ = self.flow.inference(
                token=x, token_len=torch.tensor([len(t) for t in strips]), finalize=True, n_timesteps=2, noised_mels=noise,
                meanflow=True, prompt_token=self.voice["tokens"], prompt_token_len=torch.tensor([self.voice["tokens"].shape[1]]),
                prompt_feat=self.voice["features"], prompt_feat_len=None, embedding=self.voice["speaker"])
        return [self.vocoder.inference(speech_feat=mel[i:i + 1, :, :2 * len(t)].float())[0].squeeze().numpy()
                for i, t in enumerate(strips)]


def together(items: list, size, most: int, run, room: int = 10 ** 9) -> list:
    """run() on groups of at most ``most`` items of similar size; the results in the old order.
    ``room``: a group's number of items times its largest size stays below this (for the memory)."""
    order, out = sorted(range(len(items)), key=lambda i: size(items[i])), [None] * len(items)
    while order:
        n = max(1, min(most, room // max(1, size(items[order[-1]]))))
        order, group = order[:-n], order[-n:]
        for i, r in zip(group, run([items[i] for i in group])):
            out[i] = r
    return out
