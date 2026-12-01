# Field test: a small model writes notes from one brief

**Setup.** A small, fast model (the kind free tiers serve) got exactly one thing: the `fourier_brief` result for "trigonometry" with `intent=notes`, `depth=4` ([`01-trigonometry-notes.brief.txt`](01-trigonometry-notes.brief.txt)). No tools, no search, no other context. It was asked to write the notes the student requested, following the brief.

**Review**, line by line against the brief and the maths:

| Check | Result |
|---|---|
| Contract shape (radar, core idea, rules table, one section per route cell in order, previous-year questions, recap, quick tip) | followed |
| Radar phrased as a past-sitting rate, not a forecast | yes ("In the 2016-17 CGL Tier-I sittings, about 2.2 of every 25...") |
| Recorded keys kept, solutions correct | all four real items: keys kept, working correct |
| Used the route's evidence | yes: the trap item was solved by substitution at 45 degrees and proved in general; the "loose options" torque became "every option sums to 90 degrees, so only x - y = 80 separates them" |
| Esidisi's one sentence of appreciation | yes, on the sin^6 + cos^6 cancellation |
| Invented examples labelled "Practice (not from a past paper)" | yes |
| Em dashes | none |
| Length (contract: about 700 words) | 931 words, over |
| Errors | one: in "Usual mistake", the sentence about cancelling sin^2/sin contradicts itself ("to get sin θ when it should be sin θ") |

The one error is the model's own and it sits in the only section with no evidence attached (the usual-mistake cell carries none for trigonometry). That is where a future build should add evidence: common wrong-option patterns per topic.

---

# Trigonometric Ratios

> Exam radar: In the 2016-17 CGL Tier-I sittings, about 2.2 of every 25 Quantitative Aptitude questions were trigonometric ratios, present in 18 of 20 sittings and usually near the end of the section.

## 1. Core idea

For an acute angle θ in a right triangle, the side ratios depend only on θ, not on the triangle's size. sin = opposite / hypotenuse, cos = adjacent / hypotenuse, tan = opposite / adjacent. The other three are flips: cosec = 1/sin, sec = 1/cos, cot = 1/tan.

**The rule that carries most marks is sin²θ + cos²θ = 1.** When a question looks foreign, convert everything to sin and cos and see if this identity closes it.

Question forms in past papers:

| Form group | Share of questions |
|---|---|
| sin, cos, sin cos, cos sin, sin sin | 42% |
| tan, tan tan, sec, sec tan, acute | 32% |
| cosec, cot, tan cot, sec, cosec cot | 26% |

## 2. Rules and formulas

| Rule | When to use | Example |
|---|---|---|
| **sin²θ + cos²θ = 1** | Any sin and cos mix, or a sum of squares to collapse | Practice (not from a past paper): sin²30° + cos²30° = 1/4 + 3/4 = 1 |
| 1 + tan²θ = sec²θ | tan and sec in the same question | Practice (not from a past paper): sec²A - tan²A = 1 |
| 1 + cot²θ = cosec²θ | cot and cosec in the same question | Practice (not from a past paper): cosec²A - cot²A = 1 |
| sin(90° - θ) = cos θ, cos(90° - θ) = sin θ, tan(90° - θ) = cot θ | Any "90° - θ" in the question | Practice (not from a past paper): sin(90° - 25°) = cos 25° |
| tan A = 2·tan(A/2) / (1 - tan²(A/2)) | tan A and tan(A/2) in one expression | Q1 below |

## Usual mistake

The loss is a slipped complement or a dropped square: writing sin(90° - θ) as sin θ, or cancelling sin²θ/sinθ to get sin θ when it should be sin θ.

**5-second check:** put θ = 30° into the question and into your answer. If the two values differ, the slip is in your algebra, not the formula.

## Setter's traps

Item 1 (CGL 2016 Tier-2, key B): If x = cosec θ - sin θ and y = sec θ - cos θ, the relation between x and y is A) x² + y² + 3 = 1, B) x²y²(x² + y² + 3) = 1, C) x²(x² + y² - 5) = 1, D) y²(x² + y² - 5) = 1.

- **Check at θ = 45°:** x = y = 1/√2, so x²y² = 1/4 and x² + y² + 3 = 4. Only B gives 1.
- A skips the x²y² factor (partial step). C and D move the variable outside the bracket and slip in a look-alike constant, -5.
- The striking part: x²y²(x² + y² + 3) expands to sin⁶θ + cos⁶θ + 3sin²θcos²θ, and sin⁶θ + cos⁶θ = 1 - 3sin²θcos²θ, so the 3s cancel and the whole thing is 1.

Item 2 (CGL 2016 Tier-1, key C): If cos x = sin y and cot(x - 40°) = tan(50° - y), then the values of x and y are A) 70°, 20°, B) 75°, 15°, C) 85°, 5°, D) 80°, 10°.

- Every option sums to 90°, so the first equation (x + y = 90°) eliminates nothing.
- The second equation gives x - y = 80°, which only C (85°, 5°) satisfies. Estimation separates the key; full working is not needed.

## Borrowed shortcut (from Circle)

A chord of length c in a circle of radius R subtends an angle θ at any point on the circumference, with c = 2R·sin θ. So sin θ = c / 2R, with no triangle drawn. The same rule is the extended sine rule, R = a / (2 sin A), which links a triangle's circumcentre to trig.

Practice (not from a past paper): a chord of 8 in a circle of radius 5 gives sin θ = 8/10 = 4/5, and cos θ = 3/5 follows from the identity.

## Previous-year questions

**Q1. [CGL 2017 Tier-1, 2017-08-08, cgl-2017-t1-20170808-q071]** What is the simplified value of 1 + tan A tan(A/2)?
A) sin A/2  B) cos A  C) sec A  D) sin A
**Key: C**
Solution: with t = tan(A/2), tan A = 2t/(1 - t²), so 1 + tan A·t = (1 + t²)/(1 - t²) = 1/cos A = sec A.

**Q2. [CGL 2017 Tier-1, 2017-08-08, cgl-2017-t1-20170808-q169]** What is the simplified value of sin²(90° - θ) - [sin(90° - θ)·sin θ / tan θ]? (The source flattens exponents, so "sin 2" is sin squared.)
A) 1  B) cosec θ  C) 0  D) cos θ
**Key: C**
Solution: sin(90° - θ) = cos θ, so the expression is cos²θ - (cos θ·sin θ·cos θ / sin θ) = cos²θ - cos²θ = 0.

## 60-second recap

- Sides: sin = P/H, cos = B/H, tan = P/B. Reciprocals give cosec, sec, cot.
- **sin²θ + cos²θ = 1 carries most marks. Convert to sin and cos when stuck.**
- Complements: sin(90° - θ) = cos θ and tan(90° - θ) = cot θ.
- Test θ = 30° or 45° before trusting an answer.
- Circle shortcut: chord = 2R·sin θ, so sin θ = c / 2R.

> Quick tip: test θ = 45° against the options first; it kills wrong ones faster than algebra.
