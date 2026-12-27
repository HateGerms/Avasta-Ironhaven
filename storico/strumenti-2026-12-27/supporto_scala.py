"""Solo simulazioni, in un albero temporaneo senza dati di gioco."""
from pathlib import Path
import tempfile
from unittest.mock import patch
import json
import scala


def prepara_scala(caso, turno="2026-12-24_06"):
    cartella = tempfile.TemporaryDirectory()
    caso.addCleanup(cartella.cleanup)
    root = Path(cartella.name)
    sostituzione = patch.object(scala, "RADICE", root)
    sostituzione.start()
    caso.addCleanup(sostituzione.stop)
    (root / "allineamenti").mkdir()
    (root / "registri").mkdir()
    d = dict(turno=turno, storici={}, schede={}, ultimo={})
    (root / scala.DATI).write_text(json.dumps(d))
    (root / scala.SCALA).write_text(scala.sezione(d) + "\n")
    registro(turno, {})


def registro(t, esiti):
    righe = [f"- [{k}] {v[0]} · {v[1]}" for k, v in esiti.items()]
    (scala.RADICE / "registri" / (t + ".md")).write_text(
        t + "\n## Tecnologia\n" + "\n".join(righe or ["- Nessuna variazione confermata."]) + "\n")


def letti():
    documenti = {}
    for p in (scala.SCALA, scala.DATI):
        testo = (scala.RADICE / p).read_text()
        documenti[p] = dict(content=testo, sha=scala._sha(testo))
    return documenti
