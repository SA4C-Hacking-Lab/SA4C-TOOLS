import unittest
from python_asyncio_task_inspector import inspect_source
class InspectTests(unittest.TestCase):
 def test_create_task(self): self.assertEqual(inspect_source('asyncio.create_task(run())')['calls'][0]['api'],'create_task')
 def test_gather(self): self.assertEqual(inspect_source('await asyncio.gather(a(), b())')['asyncio_api_calls'],1)
 def test_unrelated_call(self): self.assertEqual(inspect_source('print(1)')['asyncio_api_calls'],0)
if __name__=='__main__': unittest.main()
