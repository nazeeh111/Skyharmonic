"""Protect stored predictions and avoid silently treating plan checks as reruns."""
import unittest
from unittest.mock import patch
from tools import repeat


class Recovery(unittest.TestCase):
    def test_group_inputs(self):
        for name in repeat.PANELS:
            script,panel,result=repeat.group(name)
            base,inputs=repeat.snapshot(name,'node1')
            self.assertIn('tools/'+script+'.cjs',inputs)
            self.assertIn(result,inputs)
            self.assertIn('web/inference.js',inputs)
            self.assertIn('web/library.js',inputs)
            self.assertNotEqual(base,repeat.snapshot(name,'node2')[0])
            self.assertFalse(any('.local' in path for path in inputs))
            if script in ('unheard','specificity'):
                self.assertIn('tools/refinement.cjs',inputs)
                self.assertIn('docs/refinement-design.md',inputs)

    def test_changed_output(self):
        path=repeat.ROOT/'web/inference.js'
        with self.assertRaises(ValueError):repeat.copy_once(path,path,'0'*64)
        repeat.same(path,repeat.digest(path))

    def test_status_does_no_work(self):
        with patch.object(repeat.subprocess,'run',side_effect=AssertionError):
            repeat.run('precision','test-only',True)
