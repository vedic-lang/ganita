# Ganita

Ganita (गणित) is a Vedic arithmetic library. The source provides a transliterated Sanskrit API for arithmetic, trigonometry, and logarithms. The indexed Ganita 2.1.2 package provides the original `वर्ग` function, which this implementation also supports.

Run these examples with the Vedic CLI. The checks can be run from this checkout with `python tests/arithmetic.py /path/to/vedic lib.ved` using Python 3.11 or newer. Save a program as `main.ved` next to this checkout's `lib.ved`, then run `vedic main.ved`.

## Arithmetic

```vedic
आवाहन "./lib.ved";
वद(varga(7), vargamula(81), ghanamula(-27)); # ४९ ९ -३
वद(ghata(2, 10), kramagunita(5));          # १०२४ १२०
```

## Angles and triangles

```vedic
आवाहन "./lib.ved";
वद(jya(rediyana(30))); # approximately ०.५
वद(karna(3, 4));       # ५
```

## Logarithms and divisibility

```vedic
आवाहन "./lib.ved";
वद(laghu10(1000), laghu(8, 2)); # approximately ३ ३
वद(mahattama(54, 24), laghuttama(6, 8)); # ६ २४
```

## Vedic Mathematics helpers

```vedic
आवाहन "./lib.ved";
वद(ekadhikena(35), nikhilam(98, 97), bijanka(9876)); # १२२५ ९५०६ ३
```

Numbers use double precision. Root, power, logarithm, and trigonometric results can require a tolerance when compared. For trigonometry, use radians with `jya`, `kojya`, and `sparshajya`. Reduce very large angles before calling them to limit precision loss. Treat `paridhi`, `prakriti`, `ananta` (positive infinity), and `asankhya` (NaN) as read-only.

Functions raise a Vedic runtime error for invalid argument types and domains. Integer-only functions require exact integers in the range ±9,007,199,254,740,991. LCM and the exact multiplication helpers reject results outside that range. Factorials above 170 return `ananta` because the result overflows double precision. Most real-valued results also follow floating-point overflow and underflow behavior.
