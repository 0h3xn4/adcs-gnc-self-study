# m10.L3 Flight code in C

## open | A clock in the desert

[open.1 | normal | GAO/IMTEC-92-26, pp. 1, 9]
It's February, nineteen ninety one. There's a war in the Persian Gulf. Near the city of Dhahran stands a battery of air defence missiles. It's there to stop other missiles before they hit. It has been switched on for more than one hundred hours, without a break.

[open.2 | normal | GAO/IMTEC-92-26, pp. 4, 5]
A missile appears on the radar. Now the computer has to work out where to look next. For that, it needs two things. How fast the missile is, and how much time has passed. That's a simple piece of physics. Speed, times time.

[open.3 | normal | GAO/IMTEC-92-26, pp. 1, 9]
It looks at the wrong place in the sky. There's nothing there. So it does nothing. The missile hits a building where soldiers live. Twenty eight of them die.

[open.4 | question | -]
The radar worked. The formula was right. So what was wrong?

[open.5 | normal | GAO/IMTEC-92-26, pp. 5, 6, 15]
The clock. The computer counted the time in tenths of a second. And one tenth cannot be written exactly in a computer. A tiny rest is cut off, at the seventh place behind the point. After one hundred hours, these tiny rests had grown to a third of a second.

[open.6 | normal | GAO/IMTEC-92-26, pp. 9, 15]
A third of a second sounds harmless. But at the speed of that missile, it's almost seven hundred metres. The corrected program arrived one day later.

[open.7 | normal | -]
I don't tell you this to frighten you. I tell you because in the last lecture, we let a drone fly on a large computer, and everything was beautiful. Today, we move to the real chip. And there, a program can be right on paper, and still be wrong in the air.

[open.8 | key | -]
By the end of this lecture, you'll know the rules that keep flight code boring, and why boring is good. You'll know what to do with a sensor that sends nonsense. You'll know when a number stops counting. And you'll know how to prove that your C code does the same as your Python model.

## move | From the desk to the chip

[move.1 | normal | -]
Let's look at what we have. Our pilot is written in Python. It's easy to read, easy to change, and you can plot everything. That's called the design model. It says what we want. But it won't fly.

[move.2 | question | -]
Why not? The computer in the drone is a computer, too. Why don't we just put Python on it?

[move.3 | normal | -]
Because the innermost loop has to run on time. Hundreds of times in a second, and never late. A language like Python does a lot of work behind your back. It looks for memory, it cleans up, and you don't know when. For a plot, that doesn't matter. For a falling drone, it does.

[move.4 | normal | Holzmann P10, pp. 1, 2]
So flight code is often written in C. That's an old language, and it's a very plain one. It does what you write, and nearly nothing else. At NASA's laboratory for planetary missions, critical code is written in C, too. One reason is its age. There are many good tools that can check it.

[move.5 | normal | Gundy-Burlet 2013, p. 1]
There are two ways to get there. The team of the small moon probe Ladee drew its controllers as models, and a program wrote the C code from them. We take the other way. You write the C code by hand, because you should have done that once in your life.

[move.6 | normal | -]
You move three pieces. The multiplication of quaternions, with the normalisation. One step of the complementary filter. And one step of the rate controller. That's a small part, but it's the part that runs the fastest.

[move.7 | normal | -]
And there's a second file, a very short one. It's called a header. It lists the functions, what goes in, what comes out, and what happens when something is wrong. Think of it as a contract. You sign it, and the rest of the drone relies on it.

[move.8 | question | -]
So now there are two programs that should do the same thing. The Python model and the C code. What's the most important question?

[move.9 | normal | -]
Do they really do the same thing? Not, does the C code look good. Not, does it run. We've tested the model for a whole lecture. If the C code is its twin, then all of these tests count for the C code, too. If it isn't, we've tested the wrong program.

[move.10 | plain | -]
So that's the plan. We write a twin of the model, by simple rules, and then we prove that it's a twin.

## rules | Boring is good

[rules.1 | normal | Holzmann P10, pp. 1, 2]
How do you write code that you can trust? Most rule books have more than a hundred rules. Gerard Holzmann, from that same laboratory, thought that a set of rules has to be small, or nobody remembers it. So he wrote down ten. They're strict, and he said so himself.

[rules.2 | normal | Holzmann P10, p. 2, Rule 3]
We'll look at the ones that matter for us. The first one is about memory. A program can ask for memory while it's running. In C, that's called malloc. It's like a coat check. You ask for a hook, and later, you give it back.

[rules.3 | question | -]
What could go wrong with a coat check?

[rules.4 | normal | Bagnara et al. 2021, pp. 7, 8]
A lot. You may forget to give it back, and one day, all the hooks are taken. Or there are enough hooks, but only single ones between the coats, and you need five next to each other. That's called fragmentation. And how long you wait depends on the others, so you never know the time.

[rules.5 | normal | Holzmann P10, p. 2, Rule 3]
So the rule says, no new memory after the start. You take all that you need before the flight. Each array has a fixed size, and it's written in the code. A quaternion has four numbers. It'll have four numbers tomorrow, too.

[rules.6 | normal | Bagnara et al. 2021, p. 8]
The second rule. A function doesn't call itself. That's called recursion, and it can be very elegant. But each call puts something on a pile, and that pile is called the stack. How high does it get? With recursion, that's hard to say. And if the pile gets too high, it falls onto something else.

[rules.7 | normal | Holzmann P10, p. 2, Rule 2]
The third rule. Each loop has a fixed upper limit. Not, repeat until it's good enough. But, repeat at most ten times. Then you know, before the flight, that the program always comes to an end.

[rules.8 | question | -]
What do these three rules have in common?

[rules.9 | normal | -]
You can answer three questions at your desk. How much memory does it need? How long does it take? Does it always finish? You don't have to hope. That's what I mean by boring. Nothing surprises you, not even on a bad day.

[rules.10 | normal | -]
The fourth rule is from our own contract. A function has no secret memory. In C, you can keep a value inside a function, from one call to the next. That's called a static variable. It's handy, and it's a trap.

[rules.11 | normal | -]
Look at this small function. It adds a number to a sum, and it gives you the sum. You call it with one, and you get one. You call it with one again, and you get two. The same question, and another answer. How do you want to test that?

[rules.12 | normal | -]
But our controller needs a memory. The integrator has to remember its sum. So we take the memory out, and put it on the table. It's a small box, called the state. The caller owns the box, and gives it to the function each time. Now everything is visible. The same input, and the same box, give the same answer.

[rules.13 | normal | Holzmann P10, p. 4, Rule 7]
The last one. Each function gives back a status. Zero means, all good. A negative number means, I couldn't do it, so be careful with my result. And the one who calls has to look at it. A warning that nobody reads is worth nothing.

[rules.14 | key | -]
No new memory in flight, no function that calls itself, no loop without an end, no secrets, and always a status. Boring code is code that you can check.

## guard | When a sensor sends nonsense

[guard.1 | normal | -]
In the last lecture, our sensors had noise. But they always sent a number. In real life, a cable gets loose. A chip restarts in the middle of the flight. And then something arrives that isn't a number at all.

[guard.2 | normal | -]
There's even a name for that. Not a number, or short, nan. A computer writes it when a calculation makes no sense. Zero divided by zero, for example. And nan has a nasty habit. It's contagious.

[guard.3 | normal | -]
Watch what happens. We add up some numbers from a gyro. One of them is nan. From this moment on, the sum is nan. The next sample is fine again, but the sum doesn't recover. One bad sample, and the integrator is dead for the rest of the flight.

[guard.4 | question | -]
All right, you think, but my controller has a limiter at the end. If the output is larger than the limit, take the limit. If it's smaller than the negative limit, take that. Does the limiter stop the nan?

[guard.5 | normal | N1256 §7.12.14, p. 240]
No. Ask the computer, is nan larger than one? It says no. Is nan smaller than minus one? It says no. All comparisons say no. So the limiter thinks, everything is fine, and it lets the nan through to the motors. It walks past the guard, because it isn't on any list.

[guard.6 | normal | N1256 §7.12.3.2, p. 216]
So you have to ask a better question, and you ask it at the door. Is this a finite number? In C, there's a tool for exactly that. It says yes to all normal numbers and to zero. It says no to infinity, and to nan.

[guard.7 | normal | -]
And there's more that can go wrong at the door. The time step can be zero, because a timer had a hiccup. Then you divide by zero, when you calculate the speed of a change. Or a quaternion comes in with only zeros. You cannot give that a length of one, however hard you try.

[guard.8 | question | -]
So you've found nonsense at the door. What should the function do? Stop the program?

[guard.9 | normal | -]
In the air, you cannot stop. There's no blue screen for a drone, only the ground. So the contract says what to do instead, for each case. The normalisation gives back the attitude that doesn't turn anything, and an error status. The rate controller gives zero torque and an error status.

[guard.10 | normal | -]
And the filter? If the accelerometer sends nonsense, that isn't even an error. You remember the doorkeeper. The filter just doesn't use it, and believes the gyro for this one step.

[guard.11 | normal | -]
There's one line in the contract that I'd like you to think about. When something bad comes in, the rate controller leaves its state as it was. It doesn't set it to zero. Why is that better? I won't tell you. But it's a good question for a walk.

[guard.12 | normal | -]
And one more trap, and it has nothing to do with sensors. You want to turn a small arrow by ninety degrees, and write the result into the same place. The new first number comes from the old second one. So you write it down. Then you calculate the new second number from the old first one. But that one is gone. You've just written over it.

[guard.13 | normal | -]
The arrow should point up. Instead, it disappears. That's called aliasing, because one place in the memory has two names. The cure is simple. First calculate everything into your own small variables. And only at the end, copy the result.

[guard.14 | key | -]
Check at the door. Is it finite, is the time step positive, has the quaternion a length? If not, give a safe answer, and say that something was wrong.

## limit | The controller that never gives up

[limit.1 | normal | -]
Now the heart of it. The rate controller. It's a PID, one for each axis, and you know it from Module seven. But in a drone, two things are different from the paper. The commands jump, and the motors have limits.

[limit.2 | question | -]
Start with the jump. The pilot pushes the stick, and the wanted rate jumps from one moment to the next. The D part looks at how fast the error changes. What does it do?

[limit.3 | normal | FBS §11.5, p. 11-20]
It explodes. The error has jumped, so its rate of change is huge, for one single step. The motors get a kick. The book shows such a peak. And the cure is lovely. You don't look at how fast the error changes. You look at how fast the measured rate changes. The drone cannot jump, so there's no kick.

[limit.4 | normal | FBS §11.5, p. 11-20]
Do you lose anything? As long as the command stays the same, both ways are equal. So the brake still brakes. It just doesn't get excited any more when the pilot moves the stick.

[limit.5 | normal | FBS §11.4, p. 11-15]
And now the limits. A motor cannot push more than full power. You ask for more, and nothing more happens. From this moment on, the loop is open. The controller talks, and nobody listens.

[limit.6 | question | -]
The P part doesn't care. But think of the patient accountant, the I part. The error is still there. What does it do in the meantime?

[limit.7 | normal | FBS §11.4, p. 11-15]
It adds, and adds, and adds. It doesn't know that the motor is at its limit. It only sees an error that doesn't go away. When the drone finally reaches its rate, the account is overflowing. And now it has to be emptied again. That's only possible with an error in the other direction. So the drone shoots over its target.

[limit.8 | normal | FBS §11.4, p. 11-15]
It's called integrator windup, like a spring that you wind up more and more. Here's a small simulation. The command jumps, and the motor is at its limit. The rate reaches the target. But the motor still pushes with full power, although the error has long changed its sign. It shoots over by twenty five percent.

[limit.9 | normal | Caparroz et al. 2026, §3, p. 8; p. 11]
There are many cures for that. We take the simplest one. When the output is at its limit, the accountant stops counting. It's called conditional integration. The same command, the same motor, and now it shoots over by only two percent.

[limit.10 | normal | -]
Our contract is a bit more careful. It asks two questions. Would the output be over the limit? And does the error push further in the same direction? Only if both are true, the accountant stops. If the error already pulls back, counting is welcome, because it helps to get out of the limit.

[limit.11 | normal | -]
And the order matters, too. First update the integrator, and then use it. Or the other way round? Both are possible, both work, and they're not the same. The contract says which one, line by line. A twin has the same habits. What the order does to the mathematics, that's derivation D six.

[limit.12 | normal | -]
You may ask why the contract is so fussy. Why not just write, a good rate controller, please? Because then there are a hundred correct answers, and you cannot compare any of them with the model.

[limit.13 | plain | -]
So the D part looks at the measurement, the I part stops at the limit, and the order is written down.

## digits | When a number stops counting

[digits.1 | normal | -]
Back to the clock in the desert. For that, we have to look at how a computer writes a number. You have a ruler, but a strange one. It has a fixed number of marks. Near zero, the marks are close together. The further you go, the wider the gaps get.

[digits.2 | normal | Benner & Liu 2026, Table 1.1, p. 3]
There are two common rulers. The large one is called double. It has fifty three bits, and that's about sixteen digits. Python always uses it. The small one is called float. It has twenty four bits, and that's about seven digits.

[digits.3 | question | -]
Seven digits. That sounds like a lot. No sensor in the drone is that good. So where's the problem?

[digits.4 | normal | -]
Small chips are often fast only with the small ruler, so people use it, and most of the time, it's fine. The problem isn't one number. The problem is when you add something tiny to something large. A thousand times in a second, for hours.

[digits.5 | normal | -]
Let's build a clock. It starts at zero, and in each step, it adds one thousandth of a second. We write the time as a float. That's a clock that a beginner would write, and it's two lines of code. We let it run.

[digits.6 | normal | -]
After one hour, it's more than a minute slow. Nothing is broken. In each step, the new time falls between two marks, so it's rounded to the next mark. And it's always rounded in the same direction. A small error that always has the same sign is the worst kind of error.

[digits.7 | normal | -]
After five hours, it's suddenly fast. The gaps have become wider, and now it's rounded up. And after about seven hours, the most beautiful thing happens. It stops.

[digits.8 | question | -]
Why does it stop? The program still runs, and it still adds one thousandth, each time. How can a clock stand still while you're adding time to it?

[digits.9 | normal | Bagnara et al. 2021b, §1.3, p. 6]
Because the gap to the next mark is now four thousandths. You add one, and the nearest mark is the old one. So the result is the same as before. And the next time, too. For ever. It has a nice name. It's called absorption. The large number swallows the small one.

[digits.10 | normal | -]
Imagine your controller uses this clock. It takes the time now, minus the time before, and gets the time step. For seven hours, everything works. Then the time step is zero. And you divide by it. You see why we check the time step at the door.

[digits.11 | normal | -]
So how do you build a clock? You count. Use a whole number, and add one in each step. Whole numbers have no gaps. They're exact, up to the last one that fits. One, two, three. After a day, that's eighty six million, and the next step still counts.

[digits.12 | question | -]
But wait. The system in the desert did count in whole numbers. It counted tenths of a second. So why did it go wrong?

[digits.13 | normal | GAO/IMTEC-92-26, pp. 5, 6]
Because at the end, somebody needs seconds. So the count was multiplied by one tenth. And one tenth is, for a computer, what one third is for us. Zero point three, three, three, and it never ends. It was cut off after twenty four bits. The count was right, and the translation was wrong.

[digits.14 | normal | GAO/IMTEC-92-26, pp. 6, 7, 9]
And the larger the count, the larger the error. In a short test, you don't see it. After eight hours, the window in the sky had moved by a fifth. After one hundred hours, it was deadly. It would have helped to switch it off and on again. But the warning only said, very long run times. It didn't say how long.

[digits.15 | normal | -]
So take two lessons from that. Count in whole numbers. And when you need a time step, subtract the two counts first, and translate only the small difference. Then the error stays small as well, however long you've been flying.

[digits.16 | normal | -]
Small numbers have another side, too. In a drone, the quaternion is multiplied a thousand times in a second, and each time, its length changes by a tiny bit. So you normalise it. That needs a square root, and on some chips, that's slow. There's a pretty trick without a root. You'll find it in derivation D five.

[digits.17 | key | -]
A float has about seven digits. If you add something tiny to something large, it can disappear. So count time in whole numbers, and test as long as you want to fly.

## twin | Are they really twins?

[twin.1 | normal | -]
Now you've written it. It compiles, and it runs. How do you find out if it does the same as the model? You could read the code very carefully. But the one who wrote the mistake usually reads over it.

[twin.2 | normal | -]
So we let them run side by side. We take thousands of inputs, and we give the same ones to both. To the model, and to the C code. And then we compare each number that comes out. That's called back to back testing.

[twin.3 | question | -]
Which inputs would you take? Beautiful, normal ones, from a calm flight?

[twin.4 | normal | -]
Those too. But mistakes live at the edges. So you take a long flight, in which the motor goes into its limit and out again. You take accelerometer readings that the doorkeeper refuses. And then the whole box of nonsense. Nan, infinity, a time step of zero, a quaternion without a length.

[twin.5 | question | -]
You run it, and you compare. In the fifteenth digit, they're different. Is that a mistake?

[twin.6 | normal | Bagnara et al. 2021b, §1, p. 2]
Not necessarily. You've learned it at school. It doesn't matter in which order you multiply three numbers. For a computer, it does matter, because it rounds after each step. The translator of your program may also change the order. And two libraries may calculate a sine in different ways.

[twin.7 | normal | -]
So you need a tolerance. A line, and what's below it, is rounding. What's above it, is a mistake. And where do you draw this line? That's not a matter of taste. We've tried it out with a small controller and two thousand inputs.

[twin.8 | normal | -]
First, we changed only the order of one multiplication. The difference is a one, at the sixteenth place behind the point. That's harmless rounding. Then we calculated the whole thing in float. The difference is at the seventh place. Between these two worlds lies a factor of more than a billion.

[twin.9 | question | -]
Where do you put the line?

[twin.10 | normal | -]
In the empty space between them. Our grader takes the ninth place. If you put the line too low, you chase ghosts, each time you use another computer. If you put it too high, a real mistake walks through, and all your lights are green.

[twin.11 | normal | -]
But there's one case in which you accept nothing. The same C code, the same input, on the same computer, twice. That must be equal, to the last bit. If it isn't, there's a secret in there. A static variable, or some memory that nobody has filled.

[twin.12 | normal | GCC manual, Optimize Options]
A word about the translator, the compiler. It wants to make your program fast. There's a switch that's called fast math. It sounds tempting. But one of the things that it says is, I may assume that there is no nan. So the compiler may throw away your guard at the door. We've tried it. With this switch, the guard looks at a nan, and says, that's a fine number, come in.

[twin.13 | normal | Holzmann P10, p. 5, Rule 10]
And there's a much better switch. Show me all warnings. The tenth rule of Holzmann says, from the first day on, with all warnings, and not a single one may be left. Our grader does the same. A warning counts as a mistake.

[twin.14 | normal | Gundy-Burlet 2013, §§V–VI, pp. 4, 5]
What do you do with these tests when they're all green? You keep them, for ever. At Ladee, all the small tests stayed, and they ran again after each change. Then the code went onto a processor like the one in the probe, and later onto the real flight electronics. Each time, they found other things.

[twin.15 | key | -]
The same inputs for both, also the ugly ones. A tolerance between rounding and mistakes. And no difference at all, if you run it twice.

## recap | What stays

[recap.1 | normal | -]
Let's look back. The Python model says what we want. The C code is its twin that can fly. And the contract between them says each detail, also what happens on a bad day.

[recap.2 | normal | -]
Flight code is boring. All memory is there before the start. Nothing calls itself, each loop ends, nothing is secret, and everybody says if it worked.

[recap.3 | normal | -]
Nonsense is stopped at the door, because a limiter doesn't stop it. The D part looks at the measurement. The I part stops when the motor is at its limit.

[recap.4 | normal | -]
Numbers have gaps, and the gaps grow. Count time in whole numbers. And compare the twins, with a line between rounding and mistakes.

[recap.5 | normal | -]
Now it's your turn. Read the contract first, slowly, like a contract. Then write the functions, one after the other. And on paper, there are the derivations D five and D six.

[recap.6 | normal | -]
One question is left, and it's the largest one. You've tested the model, and you've tested the twin. A hundred flights in the simulator, and not one crash. Can you now promise that the drone is safe? How sure can you be after a hundred good flights? The answer is a bit of a shock, and it's the last lecture of this course.
