import tempfile, unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app import create_app
C1={'X-Role':'customer','X-Actor':'C001'}
C2={'X-Role':'customer','X-Actor':'C002'}
AG={'X-Role':'agent','X-Actor':'A001'}

class ApiTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.client=TestClient(create_app(Path(self.tmp.name)/'test.db'))
    def tearDown(self):
        self.client.close();self.tmp.cleanup()
    def create(self):
        response=self.client.post('/requests',headers=C1,json={'category':'statement','description':'Request a demo statement copy'})
        self.assertEqual(response.status_code,201)
        return response.json()['request_id']
    def test_lifecycle_audit(self):
        rid=self.create()
        self.assertEqual(self.client.patch(f'/requests/{rid}/status',headers=AG,json={'status':'IN_PROGRESS'}).status_code,200)
        self.assertEqual(self.client.patch(f'/requests/{rid}/status',headers=AG,json={'status':'RESOLVED'}).status_code,422)
        self.assertEqual(self.client.patch(f'/requests/{rid}/status',headers=AG,json={'status':'RESOLVED','note':'Demo case completed'}).status_code,200)
        self.assertEqual([x['new_status'] for x in self.client.get(f'/requests/{rid}',headers=C1).json()['history']],['OPEN','IN_PROGRESS','RESOLVED'])
    def test_customer_isolation(self):
        rid=self.create()
        self.assertEqual(self.client.get(f'/requests/{rid}',headers=C2).status_code,404)
        self.assertEqual(self.client.get('/requests',headers=C2).json(),[])
        self.assertEqual(len(self.client.get('/requests',headers=AG).json()),1)
    def test_invalid_transition(self):
        rid=self.create()
        self.assertEqual(self.client.patch(f'/requests/{rid}/status',headers=AG,json={'status':'RESOLVED','note':'No'}).status_code,409)
    def test_customer_cancel(self):
        rid=self.create()
        self.assertEqual(self.client.patch(f'/requests/{rid}/status',headers=C1,json={'status':'IN_PROGRESS'}).status_code,403)
        self.assertEqual(self.client.patch(f'/requests/{rid}/status',headers=C1,json={'status':'CANCELLED'}).status_code,200)
    def test_filter_and_terminal_state(self):
        rid=self.create()
        self.assertEqual(len(self.client.get('/requests?status=OPEN',headers=AG).json()),1)
        self.client.patch(f'/requests/{rid}/status',headers=C1,json={'status':'CANCELLED'})
        self.assertEqual(self.client.get('/requests?status=OPEN',headers=AG).json(),[])
        self.assertEqual(self.client.patch(f'/requests/{rid}/status',headers=AG,json={'status':'IN_PROGRESS'}).status_code,409)
        self.assertEqual(len(self.client.get(f'/requests/{rid}',headers=C1).json()['history']),2)
    def test_validation_and_roles(self):
        self.assertEqual(self.client.post('/requests',headers=C1,json={'category':'invalid','description':'too short'}).status_code,422)
        self.assertEqual(self.client.get('/requests',headers={'X-Role':'agent','X-Actor':'unknown'}).status_code,403)
        self.assertEqual(self.client.post('/requests',headers=AG,json={'category':'statement','description':'Valid description'}).status_code,403)
if __name__=='__main__': unittest.main()
