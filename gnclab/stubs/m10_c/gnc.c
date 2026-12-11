/*
 * gnc.c - Module 10 flight code. YOU write every function body here.
 *
 * Contract: gnc.h (read it first; do not edit it).
 * Grader:   gnclab check m10.L3
 *           It compiles this file with
 *             gcc -std=c99 -O2 -Wall -Wextra -pedantic -ffp-contract=off
 *                 -fno-stack-protector -fPIC
 *           into a shared library in a temporary folder, calls it through
 *           ctypes, and compares every function back-to-back with a Python
 *           reference.
 *
 * TODO: replace each "return GNC_ERR_NOT_IMPLEMENTED;" with your code.
 * The (void) casts only silence "unused parameter" warnings; remove them
 * when you use the parameters.
 */
#include "gnc.h"
#include <math.h>
#include <stddef.h>

int gnc_quat_mult(const double q[4], const double p[4], double out[4])
{
    (void)q; (void)p;
    out[0] = 0.0; out[1] = 0.0; out[2] = 0.0; out[3] = 0.0;
    return GNC_ERR_NOT_IMPLEMENTED;  /* TODO */
}

int gnc_quat_normalize(const double q[4], double out[4])
{
    (void)q;
    out[0] = 0.0; out[1] = 0.0; out[2] = 0.0; out[3] = 0.0;
    return GNC_ERR_NOT_IMPLEMENTED;  /* TODO */
}

int gnc_cf_step(const double q[4], const double gyro[3], const double accel[3],
                double dt, const gnc_cf_params_t *params, double q_out[4])
{
    (void)q; (void)gyro; (void)accel; (void)dt; (void)params;
    q_out[0] = 0.0; q_out[1] = 0.0; q_out[2] = 0.0; q_out[3] = 0.0;
    return GNC_ERR_NOT_IMPLEMENTED;  /* TODO */
}

int gnc_rate_pid_reset(gnc_pid_state_t *s, const double omega0[3])
{
    (void)s; (void)omega0;
    return GNC_ERR_NOT_IMPLEMENTED;  /* TODO */
}

int gnc_rate_pid_step(gnc_pid_state_t *s, const gnc_pid_gains_t *g,
                      const double omega[3], const double omega_cmd[3],
                      double dt, double tau_out[3])
{
    (void)s; (void)g; (void)omega; (void)omega_cmd; (void)dt;
    if (tau_out != NULL) {
        tau_out[0] = 0.0; tau_out[1] = 0.0; tau_out[2] = 0.0;
    }
    return GNC_ERR_NOT_IMPLEMENTED;  /* TODO */
}
