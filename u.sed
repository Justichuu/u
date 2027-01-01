#!/bin/sed -nf
# The U device in POSIX sed (stream term-rewriting homunculus).
# Evaluates not (Nx), and (Axy), or (Oxy), and bare-u refusal (U()) by rewrite rules.
# PROVENANCE.md records contributions. Equal tables do not prove authorship.
1 {
  s/.*/N1 N0 Nu A11 A10 A1u A01 A00 A0u Au1 Au0 Auu O11 O10 O1u O01 O00 O0u Ou1 Ou0 Ouu U()/
  s/N1/0/g
  s/N0/1/g
  s/Nu/u/g
  s/A0[10u]/0/g
  s/A[10u]0/0/g
  s/Au[1u]/u/g
  s/A[1u]u/u/g
  s/A11/1/g
  s/O1[10u]/1/g
  s/O[10u]1/1/g
  s/Ou[0u]/u/g
  s/O[0u]u/u/g
  s/O00/0/g
  s/U([^ )][^)]*)/u/g
  s/U()/1/g
  s/ //g
  s/^/tape       /
  p
  h
  s/.*/known      01u10u000u0u11110u1uu1/
  p
  g
  t measure
  :measure
  s/^tape       01u10u000u0u11110u1uu1$/match      1/
  t measured
  s/.*/match      0/
  :measured
  p
  s/.*/all is     OuNu/
  s/Nu/u/
  s/O[0u]u/u/
  p
  s/.*/and isn't  AuNu/
  s/Nu/u/
  s/A[1u]u/u/
  p
  q
}
