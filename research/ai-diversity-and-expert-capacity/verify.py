#!/usr/bin/env python3
"""Exact arithmetic checks; not a substitute for general Lean proofs."""
from fractions import Fraction as F
from math import comb
from itertools import product

def gate(p,d,k): return 1-p-d/2+min(d,k)
def fallback(p,d,k): return 1-p+min(d,k)/2

def opt(p,d,k,v,l):
    # Exact LP optimum: take better of release/abstention, then fill review
    # slots by marginal benefit. Both report patterns may be reviewed.
    beta=(v-l)/2; B=v*(1-p)-l*p
    A=1-d
    a=max(F(0),(B-beta*d)/A)
    b=max(F(0),beta)
    W=A*a+d*b
    for gain,mass in sorted([(v-a,A),(v-b,d)],reverse=True):
        r=min(k,mass); W+=r*gain; k-=r
    return W

def dual(p,d,k,v,l,lam):
    beta=(v-l)/2; B=v*(1-p)-l*p; t=v-lam
    M=max(F(0),beta,t)
    original=lam*k+max(F(0),B-beta*d,(1-d)*t)+d*M
    envelope=lam*k+max(M*d,B+(M-beta)*d,t+(M-t)*d)
    assert original==envelope
    return original

def finite(p,d,n,m):
    return 1-p-d/2+sum(F(min(j,m),n)*comb(n,j)*d**j*(1-d)**(n-j) for j in range(n+1))

def deriv(d,n,m):
    return -F(1,2)+sum(comb(n-1,j)*d**j*(1-d)**(n-1-j) for j in range(m))

p=F(1,10); k=F(6,100)
assert [gate(p,2*(p-q),k) for q in [F(8,100),F(7,100),F(3,100)]] == [F(92,100),F(93,100),F(89,100)]
assert [fallback(p,2*(p-q),k) for q in [F(8,100),F(7,100),F(3,100)]] == [F(92,100),F(93,100),F(93,100)]
print('Original example and fallback: PASS (exact rational arithmetic)')
count=0
for p,k,v,l in product([F(i,20) for i in range(1,10)], [F(i,20) for i in range(21)], [F(1),F(4)], [F(0),F(1,2),F(1),F(4),F(20)]):
    ds=[2*p*F(j,20) for j in range(21)]
    peak=min(k,2*p)
    assert all(gate(p,d,k)<=gate(p,peak,k) for d in ds)
    vals=[opt(p,d,k,v,l) for d in ds]
    assert all(x<=y for x,y in zip(vals,vals[1:]))
    for d,value in zip(ds,vals):
        B=v*(1-p)-l*p; beta=(v-l)/2
        a=max(F(0),(B-beta*d)/(1-d)); b=max(F(0),beta)
        # dual minimizing multiplier is among breakpoints of its convex piecewise-linear function
        assert value==min(dual(p,d,k,v,l,t) for t in [F(0),v-a,v-b,v])
        count+=1
print(f'Gate optimum, unrestricted welfare, envelope identity and primal-dual agreement: PASS ({count:,} exact cases)')
# Finite-batch derivative, verified independently via exact polynomial coefficients.
import sympy as s
z=s.symbols('z')
for n in range(2,15):
    for m in range(1,n):
        poly=-z/2+sum(s.Rational(min(j,m),n)*comb(n,j)*z**j*(1-z)**(n-j) for j in range(n+1))
        rhs=-s.Rational(1,2)+sum(comb(n-1,j)*z**j*(1-z)**(n-1-j) for j in range(m))
        assert s.expand(s.diff(poly,z)-rhs)==0
print('Finite-batch derivative: PASS (91 exact polynomial identities, n=2..14)')
for n,m in [(20,1),(100,6),(200,12)]:
    p=F(1,10); k=F(m,n)
    # locate maximum via derivative sign (exact rational bisection)
    lo,hi=F(0),2*p
    for _ in range(18):
        mid=(lo+hi)/2
        if deriv(mid,n,m)>0: lo=mid
        else: hi=mid
    print(f'Finite batch n={n}, m={m}: optimal disagreement ~ {float((lo+hi)/2):.6f}; capacity ratio {float(k):.6f}')
# Two-group examples (per incoming task); exact gains and allocation.
base=F(9,10)*F(5,2); k=F(6,100)
assert base+k*F(5,4)==F(2325,1000)
assert base+k*2==F(237,100)
base=F(9,10)
assert base+k*F(3,10)==F(918,1000)
assert base+k*F(1,2)==F(93,100)
print('Two-group welfare and throughput counterexamples: PASS')
# Algebraic identity for a finite change in lottery surplus.
D,S,g,delta=s.symbols('D S g delta', positive=True)
assert s.factor((S+g*delta)*D-S*(D+delta)-delta*(g*D-S))==0
print('Lottery marginal displacement identity: PASS')
