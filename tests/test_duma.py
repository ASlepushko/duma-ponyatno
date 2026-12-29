import os
import tempfile
import unittest
from unittest.mock import patch
import duma
class EditorialTest(unittest.TestCase):
    def meta(self):
        return {"key":"bill:100-9:2026","kind":"bill","id":"100-9","title":"Тестовый проект","stage":"Первое чтение","date":"2026-12-29","block":"federal","url":"https://sozd.duma.gov.ru/bill/100-9"}
    def draft(self):
        return dict(stars=4,headline="Тест",what="Предлагается изменение",who="Граждане",why="Цель указана",comment="Пока не закон",effective="Не вступил в силу",evidence=["Это точная цитата из документа"])
    def test_bill_status_and_rating(self):
        text=duma.render(self.meta(),self.draft())
        self.assertIn("НЕ ЗАКОН",text);self.assertIn("Влияние: ★★★★☆",text);self.assertNotIn("4/5",text)
    def test_evidence_and_skip(self):
        self.assertTrue(duma.valid_draft(self.draft(),"Это точная цитата из документа."))
        self.assertFalse(duma.valid_draft(self.draft(),"Другой текст."))
        self.assertTrue(duma.valid_draft({"stars":2,"skip_reason":"Техническая правка"},""))
    def test_bill_parser(self):
        page="""<div data-clickopen='/bill/100-9'><div class="o_txt"><p>Тест</p></div><span class="date_time">29.12.2026 10:00</span><span class="title_last_stage">Первое чтение</span><ul class="text_resh"><li>Принят в первом чтении</li></ul></div>"""
        got=list(duma.parse_bills(page));self.assertEqual(got[0]["id"],"100-9")
        self.assertIn("Первое чтение",got[0]["stage"])
    def test_dedup(self):
        with tempfile.TemporaryDirectory() as tmp,patch.dict(os.environ,{"DUMA_DB":tmp+"/state.db"}):
            db=duma.db();duma.insert(db,self.meta());duma.insert(db,self.meta())
            self.assertEqual(db.execute("SELECT count(*) FROM queue").fetchone()[0],1)
    def test_channel_no_post_permission(self):
        with patch.dict(os.environ,{"DUMA_CHANNEL":"@example"}),patch.object(duma,"telegram",side_effect=[
          {"type":"channel","id":-1001,"username":"example"},{"id":1},{"status":"administrator","can_post_messages":False}]):
            with self.assertRaises(PermissionError):duma.channel()
if __name__=="__main__":unittest.main()
