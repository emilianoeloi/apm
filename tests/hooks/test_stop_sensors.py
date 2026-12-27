"""Cenários da spec sensor-gate: o Stop só bloqueia quando o sensor do projeto falha."""

import time
from pathlib import Path

from tests.hooks._util import ProjectCase

STOP = "stop-sensors.py"


class StopSensorsTest(ProjectCase):
    def stop(self, payload=None, timeout: int = 30):
        return self.run_hook(STOP, payload if payload is not None else {"hook_event_name": "Stop"}, timeout=timeout)

    # --- Encerramento sem sensores configurados é permitido

    def test_sem_configuracao_nem_makefile_permite(self):
        result = self.stop()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stderr, "")

    def test_comando_vazio_permite(self):
        self.write_config({"sensors_command": ""})
        self.assertEqual(self.stop().returncode, 0)

    def test_comando_que_nao_e_texto_permite(self):
        self.write_config({"sensors_command": 5})
        result = self.stop()
        self.assertEqual(result.returncode, 0)
        self.assertNoTraceback(result)

    def test_makefile_com_alvo_que_falha_e_ignorado(self):
        (self.root / "Makefile").write_text("fitness:\n\tfalse\n", encoding="utf-8")
        self.assertEqual(self.stop().returncode, 0)

    def test_configuracao_corrompida_permite(self):
        self.write_config("{ isto não é json")
        result = self.stop()
        self.assertEqual(result.returncode, 0)
        self.assertNoTraceback(result)

    def test_configuracao_que_nao_e_objeto_permite(self):
        self.write_config("[1, 2, 3]")
        self.assertEqual(self.stop().returncode, 0)

    def test_payload_invalido_nao_trava(self):
        result = self.stop("isto não é json")
        self.assertEqual(result.returncode, 0)
        self.assertNoTraceback(result)

    # --- Sensores configurados rodam na raiz do projeto

    def test_sensor_que_passa_permite(self):
        self.write_config({"sensors_command": "exit 0"})
        self.assertEqual(self.stop().returncode, 0)

    def test_sensor_roda_na_raiz_do_projeto(self):
        self.write_config({"sensors_command": self.python_sensor("import os; open('cwd.txt', 'w').write(os.getcwd())")})
        result = self.stop()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(Path((self.root / "cwd.txt").read_text().strip()).resolve(), self.root)

    # --- Sensores com falha bloqueiam o encerramento

    def test_sensor_que_falha_bloqueia_e_mostra_a_saida(self):
        self.write_config({"sensors_command": self.python_sensor("print('sensor-quebrou'); raise SystemExit(3)")})
        result = self.stop()
        self.assertEqual(result.returncode, 2)
        self.assertIn("sensor-quebrou", result.stderr)
        self.assertIn("3", result.stderr)

    def test_saida_do_sensor_em_stderr_tambem_aparece(self):
        self.write_config({"sensors_command": self.python_sensor("import sys; sys.exit('erro-no-stderr')")})
        result = self.stop()
        self.assertEqual(result.returncode, 2)
        self.assertIn("erro-no-stderr", result.stderr)

    def test_saida_enorme_e_cortada_no_final(self):
        self.write_config({"sensors_command": self.python_sensor("print('x' * 20000); print('FIM-DA-SAIDA'); raise SystemExit(1)")})
        result = self.stop()
        self.assertEqual(result.returncode, 2)
        self.assertIn("FIM-DA-SAIDA", result.stderr)
        self.assertLess(len(result.stderr), 4000)

    def test_sensor_que_estoura_o_tempo_bloqueia(self):
        self.write_config({"sensors_command": "sleep 5", "sensors_timeout_seconds": 1})
        result = self.stop(timeout=20)
        self.assertEqual(result.returncode, 2)
        self.assertIn("tempo", result.stderr.lower())

    def test_estouro_do_tempo_nao_deixa_processo_orfao(self):
        # O filho herda a saída do sensor e escreve em pulso.txt a cada 0,1 s, por 10 s, enquanto estiver vivo.
        filho = "import time\nfor _ in range(100):\n    open('pulso.txt', 'a').write('x')\n    time.sleep(0.1)"
        sensor = self.python_sensor(f"import subprocess, sys; subprocess.run([sys.executable, '-c', {filho!r}])")
        self.write_config({"sensors_command": sensor, "sensors_timeout_seconds": 2})
        inicio = time.monotonic()
        result = self.stop(timeout=25)
        self.assertLess(time.monotonic() - inicio, 9, "o hook esperou o filho do sensor terminar")
        self.assertEqual(result.returncode, 2)
        pulso = self.root / "pulso.txt"
        self.assertTrue(pulso.exists(), "o filho do sensor nem chegou a iniciar")
        antes = pulso.stat().st_size
        time.sleep(1)
        self.assertEqual(pulso.stat().st_size, antes, "o filho do sensor continuou vivo depois do estouro de tempo")

    def test_timeout_invalido_usa_o_padrao(self):
        self.write_config({"sensors_command": "exit 0", "sensors_timeout_seconds": "muito"})
        self.assertEqual(self.stop().returncode, 0)

    # --- Encerramento já forçado não entra em laço

    def test_stop_hook_active_libera_sem_rodar_o_comando(self):
        self.write_config({"sensors_command": "touch rodou.txt; exit 1"})
        result = self.stop({"hook_event_name": "Stop", "stop_hook_active": True})
        self.assertEqual(result.returncode, 0)
        self.assertFalse((self.root / "rodou.txt").exists())


if __name__ == "__main__":
    import unittest

    unittest.main()
