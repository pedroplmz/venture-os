"""Run an isolated, two-checkout engineering recovery demo and a paired rubric."""
import json
from pathlib import Path
import subprocess
import tempfile
import time
import unittest

from test_relay import Fixture, commit, git

class Demo(Fixture):
    def runTest(self):
        a, b = self.repo, self.root / "provider-b"
        unit = commit(a,"app/test_calc.py", """import unittest
from core import total
class Checks(unittest.TestCase):
    def test_positive(self):
        self.assertEqual(total(5, 2), 7)
    def test_negative(self):
        with self.assertRaises(ValueError):
            total(5, -2)
if __name__ == '__main__':
    unittest.main()
""")
        head = commit(a,"app/core.py","def total(a, b):\n    return a + b\n")
        import sys, os
        env = dict(os.environ,PYTHONDONTWRITEBYTECODE="1")
        command=[sys.executable,"app/test_calc.py"]
        partial = subprocess.run(command,cwd=a,capture_output=True,text=True,env=env)
        assert partial.returncode == 1 and "test_negative" in partial.stderr
        cp = dict(self.payload,base=unit,head=head,completed=["positive"],pending=["negative"],
                  tests={"positive":"pass","negative":"fail"},
                  next={"kind":"test","path":"app/test_calc.py"})
        self.call("init","--allow","a","--allow","b","--require","positive","--require","negative",
                  checkpoint=cp)
        self.call("interrupt","I001","a",1)
        # The sole available handoff text in the control is deliberately ordinary prose.
        control="I got the invoice total working on relay-demo. Finish the negative input case and run python3 app/test_calc.py."
        # Predeclared check: exact checkpoint SHA, exact next command, explicit pending criterion
        # mapped to its failing state. The control gets no credit for inferred facts.
        def score(message):
            return [head in message, "python3 app/test_calc.py" in message,
                    "negative=fail" in message]
        git(self.root,"clone","-q","--no-local","-c","core.autocrlf=false",str(a),str(b))
        git(b, "config", "user.name", "Synthetic")
        git(b, "config", "user.email", "synthetic@example.invalid")
        self.repo=b
        started=time.perf_counter()
        self.call("claim","I001","b",2)
        brief=self.call("resume","I001","b",3)
        lookup_ms=(time.perf_counter()-started)*1000
        assert brief["head"]==git(b,"rev-parse","HEAD")
        assert brief["next_argv"]==command
        assert brief["pending"]==["negative"] and brief["tests"]["negative"]=="fail"
        report=brief["head"]+" "+"python3 "+brief["next_argv"][1]+" negative="+brief["tests"]["negative"]
        replay=subprocess.run(command,cwd=b,capture_output=True,text=True,env=env)
        assert replay.returncode==1 and "test_negative" in replay.stderr
        final=commit(b,"app/core.py","def total(a, b):\n    if min(a,b) < 0:\n        raise ValueError('negative input')\n    return a + b\n")
        verified=subprocess.run(command,cwd=b,capture_output=True,text=True,env=env,check=True)
        assert "Ran 2 tests" in verified.stderr
        done=self.call("finish","I001","b",3,checkpoint=dict(cp,owner="b",head=final,
           completed=["positive","negative"],pending=[],next=None,tests={"positive":"pass","negative":"pass"}))
        assert done["status"]=="done"
        print(json.dumps(dict(control=control,criteria=["exact_revision","exact_command","pending_criterion_with_status"],
            prose=score(control),structured=score(report),resumed_tests=2,final_status=done["status"],
            structured_claim_and_resume_ms=round(lookup_ms,2),provider_a_head=head,provider_b_head=final)))

if __name__=="__main__":
    result=unittest.TextTestRunner().run(unittest.TestSuite([Demo()]))
    raise SystemExit(not result.wasSuccessful())
