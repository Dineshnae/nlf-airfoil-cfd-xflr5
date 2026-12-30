/* The Ubuntu package of XFOIL 6.99 is compiled so that any invalid floating-point
   operation ends the program (Launchpad bug 1885919). The original Makefile does not
   ask for that. This one function, loaded before libgfortran, leaves the processor's
   normal IEEE behaviour in place. The XFOIL binary itself is not changed. */
void _gfortran_set_fpe(int mask) { (void)mask; }
