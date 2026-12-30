"""Check relative links before a documentation page moves into a ZIP."""
import unittest
from unittest.mock import patch

from tools.release import check_links, desktop, scorer, LIVE_FILES, SCORER_FILES, SCORER_PREFIXES, ROOT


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

    def test_link_targets_in_shipped_inventories(self):
        # A source ZIP has no Git index. Use the public package directories
        # and named files only, including the JS linked by the clock guide.
        names={name for name in LIVE_FILES|SCORER_FILES if (ROOT/name).is_file()}
        for prefix in (*SCORER_PREFIXES,'web/'):
            names.update(p.relative_to(ROOT).as_posix() for p in (ROOT/prefix).rglob('*')
                         if p.is_file() and '__pycache__' not in p.parts and not p.name.startswith('.'))
        for inventory,guide in [(desktop(names),'docs/listen.md'),(scorer(names),'SCORER.md')]:
            self.assertIn('web/time-options.js',inventory)
            members={name:name for name in inventory}
            members['README.md']=guide
            check_links(members)
            del members['web/time-options.js']
            with self.assertRaisesRegex(ValueError,'time-options.js'):check_links(members)
        self.assertIn('web/clock-view.js',desktop(names))
        self.assertNotIn('web/clock-view.js',scorer(names))
        with self.assertRaisesRegex(ValueError,'Incomplete live app'):
            desktop(names-{'web/time-options.js'})

    def test_location_after_copy(self):
        links = b'[Field](protocol/field.md#step) [External](https://example.org/)'
        with patch('tools.release.document', side_effect={'docs/start.md': links, 'body': b''}.__getitem__):
            members = {'docs/start.md': 'docs/start.md', 'docs/protocol/field.md': 'body'}
            check_links(members)
            with self.assertRaisesRegex(ValueError, 'README.md'):
                check_links({**members, 'README.md': 'docs/start.md'}, preview=True)
