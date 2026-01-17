import unittest
from app import create_app, db
from app.models.catalog import Biblio, BookItem, BookItemStatus
from app.models.item_state import ItemStateManager, AvailableState, LoanedState, OnHoldShelfState, LostState, DamagedState

class TestStatePattern(unittest.TestCase):
    def setUp(self):
        self.app = create_app('testing')
        self.app_context = self.app.app_context()
        self.app_context.push()
        db.create_all()

    def tearDown(self):
        db.session.remove()
        db.drop_all()
        self.app_context.pop()

    def test_initial_state(self):
        item = BookItem(barcode="123", biblio_id=1)
        self.assertEqual(item.status, BookItemStatus.AVAILABLE)
        self.assertIsInstance(item.state, AvailableState)
        self.assertTrue(item.can_checkout())
        self.assertFalse(item.can_return())

    def test_state_transitions(self):
        item = BookItem(barcode="123", biblio_id=1)
        
        # Test transition to LOANED
        ItemStateManager.transition_to_loaned(item)
        self.assertEqual(item.status, BookItemStatus.LOANED)
        self.assertIsInstance(item.state, LoanedState)
        self.assertFalse(item.can_checkout())
        self.assertTrue(item.can_return())
        
        # Test transition to AVAILABLE
        ItemStateManager.transition_to_available(item)
        self.assertEqual(item.status, BookItemStatus.AVAILABLE)
        self.assertIsInstance(item.state, AvailableState)
        
        # Test transition to ON_HOLD_SHELF
        ItemStateManager.transition_to_hold_shelf(item)
        self.assertEqual(item.status, BookItemStatus.ON_HOLD_SHELF)
        self.assertIsInstance(item.state, OnHoldShelfState)
        self.assertTrue(item.can_checkout()) # Can checkout to hold requester

    def test_invalid_transitions(self):
        item = BookItem(barcode="123", biblio_id=1, status=BookItemStatus.LOANED)
        
        # Cannot checkout a loaned item again (using convenience method logic if enforced, 
        # but here we test manager explicitly)
        with self.assertRaises(ValueError):
             ItemStateManager.transition_to_loaned(item)
             
    def test_all_states_mapped(self):
        for status in BookItemStatus:
            state = ItemStateManager.get_state(status.value)
            self.assertIsNotNone(state)
            self.assertEqual(state.get_status_name(), status.value)

if __name__ == '__main__':
    unittest.main()
