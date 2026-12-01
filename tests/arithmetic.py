import math
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

vedic = Path(sys.argv[1]).resolve()
library = Path(sys.argv[2]).resolve()
cases = [
    ("paridhi", math.pi), ("prakriti", math.e), ("ananta", math.inf),
    ("asankhya", math.nan), ("वर्ग(7)", 49), ("varga(7)", 49),
    ("ghana(-4)", -64), ("vargamula(0)", 0), ("ghanamula(-27)", -3),
    ("parama(-21)", 21), ("urdhva(-1.24)", -1), ("adhah(-1.24)", -2),
    ("urdhva(1.24)", 2), ("adhah(1.24)", 1), ("kramagunita(0)", 1),
    ("kramagunita(5)", 120), ("kramagunita(171)", math.inf),
    ("ghata(0, 0)", 1), ("ghata(-2, 3)", -8), ("ghata(2, -5)", 0.03125),
    ("mahattama(-54, 24)", 6), ("mahattama(0, 0)", 0),
    ("laghuttama(-6, 8)", 24), ("laghuttama(0, 0)", 0),
    ("jya(0)", 0), ("kojya(paridhi / 2)", 0), ("sparshajya(paridhi / 4)", 1),
    ("amsha(paridhi)", 180), ("rediyana(180)", math.pi),
    ("karna(3, 4)", 5), ("karna(0, 0)", 0),
    ('karna(अंक("1e308"), अंक("1e308"))', math.hypot(1e308, 1e308)),
    ("laghu(8, 2)", 3), ("laghu(8, 0.5)", -3), ("laghu10(1000)", 3),
    ("ekadhikena(-35)", 1225), ("nikhilam(98, 97)", 9506),
    ("nikhilam(102, -97)", -9894), ("nikhilam(1, 9007199254740991)", 9007199254740991),
    ("bijanka(0)", 0), ("bijanka(-9876)", 3),
    ('vargamula(अंक("5e-324"))', math.sqrt(5e-324)),
    ('ghanamula(अंक("-1e308"))', math.cbrt(-1e308)),
]
rng = random.Random(0)
for _ in range(30):
    x = rng.uniform(-100, 100)
    a = 10 ** rng.uniform(-200, 200)
    b = 10 ** rng.uniform(-2, 2)
    exponent = rng.uniform(-1.5, 1.5)
    for name, reference in [("jya", math.sin), ("kojya", math.cos), ("sparshajya", math.tan)]:
        cases.append((f'{name}(अंक("{x}"))', reference(x)))
    cases.extend([
        (f'vargamula(अंक("{a}"))', math.sqrt(a)),
        (f'ghanamula(अंक("{-a}"))', math.cbrt(-a)),
        (f'ghata(अंक("{a}"), अंक("{exponent}"))', a ** exponent),
        (f'laghu(अंक("{a}"), अंक("{b}"))', math.log(a, b)),
    ])

errors = {
    "vargamula(-1)": "अनृणा सङ्ख्या",
    "kramagunita(-1)": "अनृणः पूर्णाङ्कः",
    "kramagunita(1.5)": "निर्दिष्टसीमायां पूर्णाङ्कः",
    "mahattama(9007199254740992, 2)": "निर्दिष्टसीमायां पूर्णाङ्कः",
    "laghuttama(9007199254740991, 2)": "निर्दिष्टसीमायां पूर्णाङ्कः",
    "ghata(0, -1)": "शून्येन भागः निषिद्धः",
    "ghata(-8, 0.5)": "पूर्णाङ्कः घातः",
    "sparshajya(paridhi / 2)": "कोज्या शून्या",
    "laghu(8, 1)": "एकभिन्नश्च आधारः",
    "laghu10(0)": "धना सङ्ख्या",
    "ekadhikena(34)": "पञ्चान्तः",
    "varga(asankhya)": "परिमिता सङ्ख्या",
    'jya("text")': "परिमिता सङ्ख्या",
}
prefix = f'आवाहन "{library}";\n'
digits = str.maketrans("०१२३४५६७८९", "0123456789")
with tempfile.TemporaryDirectory() as scratch:
    script = Path(scratch) / "test.ved"

    def run(source):
        script.write_text(source, encoding="utf-8")
        return subprocess.run([vedic, script], text=True, capture_output=True, timeout=30)

    for start in range(0, len(cases), 25):
        batch = cases[start:start + 25]
        output = run(prefix + "".join(f"वद({expression});\n" for expression, _ in batch))
        assert output.returncode == 0, output.stderr
        lines = output.stdout.splitlines()
        assert len(lines) == len(batch)
        for (expression, expected), result in zip(batch, lines, strict=True):
            actual = float(result.translate(digits))
            if math.isnan(expected):
                assert math.isnan(actual), (expression, result)
            else:
                assert math.isclose(actual, expected, rel_tol=3e-12, abs_tol=0.0), (expression, expected, result)
    for expression, message in errors.items():
        result = run(prefix + expression + ";\n")
        assert result.returncode == 70 and message in result.stderr, (expression, result)
    examples = re.findall(r"```vedic\n(.*?)```", library.with_name("README.md").read_text(), re.S)
    for example in examples:
        result = run(example.replace("./lib.ved", str(library)))
        assert result.returncode == 0, result.stderr
    print(f"{len(cases)} numeric checks, {len(errors)} runtime error checks, and {len(examples)} README examples passed.")
