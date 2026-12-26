"""Day builder checks use local tar members and a supplied listing only."""
from __future__ import annotations

from hashlib import sha256
from pathlib import Path
from unittest.mock import patch
import io
import json
import tarfile
import unittest

from sky import day, archive, server
from tests.test_traffic import archive_object, temp


class DayBuilder(unittest.TestCase):
    def setUp(self):
        (server.ROOT/'.local').mkdir(mode=0o700, exist_ok=True)
        self.tmp=temp()
        self.addCleanup(self.tmp.cleanup)
        self.folder=Path(self.tmp.name)
        self.cache=self.folder/'in'
        self.dest=self.folder/'out'
        self.cache.mkdir()
        self.date='2026-01-01'
        self.tag=day.tag_for(self.date)
        self.manifest=self.cache/(self.tag+'.json')
        self.name=self.tag+'.tar'
        self.url=f'https://github.com/adsblol/globe_history_2026/releases/download/{self.tag}/{self.name}'
        payload=json.dumps(archive_object()).encode()
        f=io.BytesIO()
        with tarfile.open(fileobj=f,mode='w') as tar:
            item=tarfile.TarInfo('traces/trace_full_example')
            item.size=len(payload)
            tar.addfile(item,io.BytesIO(payload))
        self.raw=f.getvalue()

    def listing(self,**changes):
        info=dict(name=self.name,browser_download_url=self.url,size=len(self.raw),
                  digest='sha256:'+sha256(self.raw).hexdigest())
        info.update(changes)
        return json.dumps(dict(tag_name=self.tag,assets=[info])).encode()

    def run_day(self,offline=True):
        return day.prepare_day(self.date,offline,self.dest,self.cache)

    def test_offline_round_trip_then_reuse(self):
        self.manifest.write_bytes(self.listing())
        (self.cache/self.name).write_bytes(self.raw)
        with patch.object(day,'urlopen',side_effect=AssertionError),patch.object(day.subprocess,'run',side_effect=AssertionError):
            path=self.run_day()
            self.assertGreater(day.check_bundle(path,self.tag)['positions'],0)
            before=path.stat().st_mtime_ns
            with patch.object(archive,'bulk',side_effect=AssertionError):
                self.assertEqual(self.run_day(False),path)
            self.assertEqual(before,path.stat().st_mtime_ns)
            with self.assertRaises(ValueError):day.check_bundle(path,day.tag_for('2026-01-02'))
            path.write_bytes(b'broken input')
            with self.assertRaises(ValueError):self.run_day()
            self.assertEqual(path.read_bytes(),b'broken input')

    def test_reject_bad_listing_before_writing(self):
        for bad in [b'{}',self.listing(browser_download_url="https://invalid.example"),
                    self.listing(size=-1),self.listing(digest='sha256:abc')]:
            result=io.BytesIO(bad);result.status=200
            with patch.object(day,'urlopen',return_value=result),patch.object(day.subprocess,'run',side_effect=AssertionError):
                with self.assertRaises((ValueError,KeyError)):self.run_day(False)
            self.assertFalse(self.manifest.exists())
            self.assertFalse(self.dest.exists())

    def test_offline_without_cache_and_bad_part(self):
        with patch.object(day,'urlopen',side_effect=AssertionError):
            with self.assertRaises(ValueError):self.run_day()
            self.manifest.write_bytes(self.listing())
            (self.cache/self.name).write_bytes(bytes(len(self.raw)))
            with self.assertRaisesRegex(ValueError,'SHA-256'):self.run_day()
            self.assertFalse(self.dest.exists())

    def test_public_date_only(self):
        response=io.BytesIO(self.listing());response.status=200
        def downloaded(cmd,**kwargs):
            self.assertEqual(cmd[-1],self.url)
            self.assertTrue(kwargs['check'])
            Path(cmd[cmd.index('--output')+1]).write_bytes(self.raw)
        with patch.object(day,'urlopen',return_value=response) as first,patch.object(day.subprocess,'run',side_effect=downloaded):
            index=self.run_day(False)
            self.assertTrue(index.is_file())
            first.assert_called_once_with('https://api.github.com/repos/adsblol/globe_history_2026/releases/tags/'+self.tag,timeout=45)
