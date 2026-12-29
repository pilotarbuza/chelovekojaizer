import json
import re
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "skills" / "chelovekojaizer" / "scripts"))
import check  # noqa: E402

AI = {
    "en": "The festival stands as a testament to the town's rich cultural heritage, highlighting its importance. "
          "It is not just an event, but a movement. Experts say it plays a crucial role.",
    "ru": "В современном мире данный проект играет ключевую роль в развитии региона. "
          "Это не просто инициатива, а важный шаг. Важно отметить, что эксперты считают его успешным.",
    "tr": "Günümüzde bu uygulama eğitimde önemli bir rol oynamaktadır. Bu bağlamda uygulama sadece öğrencilere "
          "değil aynı zamanda öğretmenlere de katkı sağlamaktadır.",
}
HUMAN = {
    "en": "The bus was late again. I walked, got soaked, and reached the lab at ten. Nobody had noticed.",
    "ru": "Автобус опять опоздал. Я пошел пешком, промок и добрался до лаборатории к десяти. Никто не заметил.",
    "tr": "Otobüs yine geç kaldı. Yürüdüm, ıslandım, laboratuvara onda vardım. Kimse fark etmedi.",
}


def ids(text, lang):
    return {f["id"] for f in check.find_patterns(text, lang)}


class Patterns(unittest.TestCase):
    def test_every_regex_compiles_and_ids_are_unique(self):
        seen = set()
        for path in check.DATA.glob("*.json"):
            for p in json.loads(path.read_text(encoding="utf-8"))["patterns"]:
                re.compile(p["regex"])
                self.assertNotIn(p["id"], seen)
                seen.add(p["id"])
                self.assertIn(p["evidence"], "ABCD")
                self.assertIn(p["severity"], (1, 2, 3))

    def test_language_detection(self):
        for source in (AI, HUMAN):
            for lang, text in source.items():
                self.assertEqual(check.detect_language(text), lang)

    def test_stock_phrases_are_found(self):
        self.assertLessEqual({"en-significance", "en-ing-tail", "en-negative-parallelism", "en-vague-attribution"},
                             ids(AI["en"], "en"))
        self.assertLessEqual({"ru-significance", "ru-era-opener", "ru-negative-parallelism", "ru-editorial-aside",
                              "ru-vague-attribution"}, ids(AI["ru"], "ru"))
        self.assertLessEqual({"tr-significance", "tr-era-opener", "tr-framing-connector", "tr-negative-parallelism"},
                             ids(AI["tr"], "tr"))

    def test_plain_text_is_clean(self):
        for lang, text in HUMAN.items():
            self.assertEqual(ids(text, lang), set(), lang)

    def test_turkish_capital_i(self):
        self.assertIn("tr-assistant-voice", ids("İşte düzeltilmiş metin: ...", "tr"))
        self.assertIn("tr-conclusion", ids("SONUÇ OLARAK, iş bitti.", "tr"))

    def test_russian_data_is_not_dannyj(self):
        self.assertNotIn("ru-dannyj", ids("Данные собрали в мае. По этим данным цена выросла. Данных мало.", "ru"))

    def test_russian_bureaucratic_chain(self):
        self.assertIn("ru-genitive-chain", ids("Повышение уровня эффективности использования ресурсов.", "ru"))
        self.assertIn("ru-hidden-verb", ids("Отдел осуществляет контроль.", "ru"))
        self.assertEqual(ids("Рост производства и учреждения культуры.", "ru"), set())

    def test_russian_calque(self):
        self.assertIn("ru-calque-found", ids("Комиссия нашла, что приборы не работали.", "ru"))
        self.assertEqual(ids("Комиссия нашла документы. Комиссия установила, что все верно.", "ru"), set())

    def test_russian_number_grouping(self):
        self.assertIn("ru-four-digit-space", ids("В баках было 7 682 литра.", "ru"))
        self.assertEqual(ids("Было 7682 литра, нужно 22 300, а всего 1 200 000.", "ru"), set())

    def test_traces_in_links_but_not_in_code(self):
        self.assertIn("chatbot-citation", ids("See https://a.org/?utm_source=chatgpt.com now", "en"))
        self.assertNotIn("chatbot-citation", ids("Search for `oaicite` in the file.", "en"))

    def test_quotations_and_code_are_skipped(self):
        self.assertEqual(ids("Он сказал: «Это играет ключевую роль в жизни города».", "ru"), set())
        self.assertEqual(ids("```\nIt plays a crucial role.\n```\n", "en"), set())

    def test_unclosed_quotes_stay_fast(self):
        start = time.time()
        check.analyse("«" * 20000, "ru")
        self.assertLess(time.time() - start, 2)

    def test_line_numbers(self):
        hit = check.find_patterns("One.\n\nTwo.\n\nIn conclusion, it works.\n", "en")[0]["hits"][0]
        self.assertEqual(hit["line"], 5)


class Metrics(unittest.TestCase):
    def test_abbreviations_do_not_split(self):
        self.assertEqual(len(check.sentences("Длина 3.5 м, т. е. мало. См. рис. 2 ниже. Всё.", "ru")), 3)
        self.assertEqual(len(check.sentences("Dr. Smith used tools, e.g. a lathe. It broke.", "en")), 2)

    def test_variation(self):
        flat = "one two three four five. " * 10
        self.assertEqual(check.metrics(flat, "en")["sentence_length_cv"], 0)
        self.assertIsNone(check.metrics(HUMAN["en"], "en")["sentence_length_cv"])

    def test_triads_without_conjunction(self):
        for s, n in (("Красная ручка, оценка, новая тема.", 1), ("К порядку работы, обучению, инструкциям.", 1),
                     ("Fast, cheap and reliable.", 1), ("Один, два, три, четыре.", 0), ("Он пришел, и мы ушли домой вместе.", 0)):
            self.assertEqual(check.count_triads([s]), n, s)

    def test_paragraph_variation(self):
        self.assertEqual(check.metrics("One two three.\n\n" * 5, "en")["paragraph_length_cv"], 0)
        self.assertIsNone(check.metrics("One two three.", "en")["paragraph_length_cv"])

    def test_turkish_morphology(self):
        m = check.metrics("Okuyarak ve yazarak öğrenmektedir. Çalışmaktadırlar. Eve gitti.", "tr")
        self.assertAlmostEqual(m["maktadir_sentence_share"], 0.667)
        self.assertEqual(m["arak_chain_sentences"], 1)

    def test_empty_text(self):
        self.assertEqual(check.analyse("", "en")["metrics"]["words"], 0)

    def test_repeated_openers(self):
        self.assertEqual(check.repeated_openers("We ran. We ate. We slept. They left.", "en"), [{"word": "we", "run": 3}])


class Compare(unittest.TestCase):
    def test_reformatted_numbers_and_inflected_names_match(self):
        self.assertTrue(check.compare("В Казани прошло 10 000 человек, 1,5 км.", "Казань: 10000 человек и 1.5 км.", "ru")["ok"])
        self.assertTrue(check.compare("Bütçe Konya'da 1.000 lira.", "Bugün Konya için 1000 lira.", "tr")["ok"])

    def test_lost_and_invented_facts(self):
        r = check.compare("Sales rose 12% in 2024, says https://a.org/x.", "Sales rose 15% in 2024.", "en")
        self.assertEqual(r["lost"]["numbers"], ["12"])
        self.assertEqual(r["added"]["numbers"], ["15"])
        self.assertEqual(r["lost"]["links"], ["https://a.org/x"])
        self.assertFalse(r["ok"])

    def test_terms(self):
        r = check.compare("The angle of attack grew.", "The angle grew.", "en", ["angle of attack"])
        self.assertEqual(r["lost"]["terms"], ["angle of attack"])


class Cli(unittest.TestCase):
    def test_calibrate_then_check(self):
        with tempfile.TemporaryDirectory() as d:
            for i in range(20):
                Path(d, f"{i}.txt").write_text((HUMAN["en"] + " ") * (7 + i % 3), encoding="utf-8")
            base = str(Path(d, "base.json"))
            self.assertEqual(check.main(["calibrate", d, "--lang", "en", "-o", base]), 0)
            self.assertEqual(check.main(["check", str(Path(d, "0.txt")), "--baseline", base]), 0)

    def test_strict_and_missing_file(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d, "a.txt")
            f.write_text("Certainly! Here is the text.", encoding="utf-8")
            self.assertEqual(check.main(["check", str(f), "--strict"]), 1)
            self.assertEqual(check.main(["check", str(Path(d, "nope.txt"))]), 2)


if __name__ == "__main__":
    unittest.main()
