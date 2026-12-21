import unittest
from unittest.mock import patch

from lolstaticdata.champions.pull_champions_wiki import LolWikiDataHandler


class ChampionDataTests(unittest.TestCase):
    @patch("lolstaticdata.champions.pull_champions_wiki.requests.get")
    def test_reads_raw_champion_data_without_html(self, get):
        get.return_value.text = '''-- <pre>
return {
  ["Aatrox"] = {
    ["id"] = 266, -- Champion ID
    ["date"] = "2013-06-13",
  },
}
-- </pre>
'''
        handler = LolWikiDataHandler(process_skins=False)
        with patch.object(handler, "_render_champion_data") as render:
            self.assertEqual(list(handler.get_champions()), [render.return_value])

        render.assert_called_once_with("Aatrox", {"id": 266, "date": "2013-06-13"})
        get.assert_called_once_with(
            "https://wiki.leagueoflegends.com/en-us/Module:ChampionData/data?action=raw",
            timeout=30,
        )
        get.return_value.raise_for_status.assert_called_once_with()

    @patch("lolstaticdata.champions.pull_champions_wiki.requests.get")
    def test_rejects_html_before_loading_skins(self, get):
        get.return_value.text = "<html>Service unavailable</html>"
        with self.assertRaisesRegex(ValueError, "Lua champion data table.*action=raw"):
            list(LolWikiDataHandler().get_champions())
        get.assert_called_once()
