"""Check relative links before a documentation page moves into a ZIP."""
import unittest
from unittest.mock import patch

from tools.release import check_links, LIVE_FILES


class PackageLinks(unittest.TestCase):
    def test_desktop_and_scorer_guides(self):
        guides = {name: name for name in LIVE_FILES}
        guides['README.md'] = 'docs/listen.md'
        check_links(guides)
        check_links({**guides, 'README.md': 'SCORER.md'})
        del guides['results/traffic-check.json']
        with self.assertRaisesRegex(ValueError, 'traffic-check.json'):
            check_links(guides)
        check_links(guides, preview=True)

    def test_location_after_copy(self):
        links = b'[Field](protocol/field.md#step) [External](https://example.org/)'
        with patch('tools.release.document', side_effect={'docs/start.md': links, 'body': b''}.__getitem__):
            members = {'docs/start.md': 'docs/start.md', 'docs/protocol/field.md': 'body'}
            check_links(members)
            with self.assertRaisesRegex(ValueError, 'README.md'):
                check_links({**members, 'README.md': 'docs/start.md'}, preview=True)
