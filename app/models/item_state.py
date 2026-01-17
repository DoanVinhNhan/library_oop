"""
Book Item State Pattern - Manages book item states
Implements State Pattern for cleaner state management
"""
from abc import ABC, abstractmethod
from app.models.catalog import BookItemStatus

class ItemState(ABC):
    """Abstract base class for item states"""
    
    @abstractmethod
    def can_checkout(self):
        """Check if item can be checked out in this state"""
        pass
    
    @abstractmethod
    def can_return(self):
        """Check if item can be returned in this state"""
        pass
    
    @abstractmethod
    def can_hold(self):
        """Check if item can be placed on hold in this state"""
        pass
    
    @abstractmethod
    def get_status_name(self):
        """Get status name"""
        pass

class AvailableState(ItemState):
    """Item is available for checkout"""
    
    def can_checkout(self):
        return True
    
    def can_return(self):
        return False
    
    def can_hold(self):
        return False  # No need to hold if available
    
    def get_status_name(self):
        return BookItemStatus.AVAILABLE.value

class LoanedState(ItemState):
    """Item is currently loaned out"""
    
    def can_checkout(self):
        return False
    
    def can_return(self):
        return True
    
    def can_hold(self):
        return True  # Can place hold for when it's returned
    
    def get_status_name(self):
        return BookItemStatus.LOANED.value

class OnHoldShelfState(ItemState):
    """Item is on hold shelf waiting for pickup"""
    
    def can_checkout(self):
        return True  # Can checkout to the person who placed hold
    
    def can_return(self):
        return False
    
    def can_hold(self):
        return True  # Others can place hold for after current hold
    
    def get_status_name(self):
        return BookItemStatus.ON_HOLD_SHELF.value

class LostState(ItemState):
    """Item is lost"""
    
    def can_checkout(self):
        return False
    
    def can_return(self):
        return False
    
    def can_hold(self):
        return False
    
    def get_status_name(self):
        return BookItemStatus.LOST.value

class DamagedState(ItemState):
    """Item is damaged"""
    
    def can_checkout(self):
        return False
    
    def can_return(self):
        return True  # Can be returned if it was damaged while loaned
    
    def can_hold(self):
        return False
    
    def get_status_name(self):
        return BookItemStatus.DAMAGED.value

class ItemStateManager:
    """Manages state transitions for book items"""
    
    # State instances
    STATES = {
        BookItemStatus.AVAILABLE.value: AvailableState(),
        BookItemStatus.LOANED.value: LoanedState(),
        BookItemStatus.ON_HOLD_SHELF.value: OnHoldShelfState(),
        BookItemStatus.LOST.value: LostState(),
        BookItemStatus.DAMAGED.value: DamagedState()
    }
    
    @classmethod
    def get_state(cls, status_value):
        """Get state object for a status value"""
        return cls.STATES.get(status_value, AvailableState())
    
    @classmethod
    def can_checkout(cls, item):
        """Check if item can be checked out"""
        state = cls.get_state(item.status)
        return state.can_checkout()
    
    @classmethod
    def can_return(cls, item):
        """Check if item can be returned"""
        state = cls.get_state(item.status)
        return state.can_return()
    
    @classmethod
    def can_hold(cls, item):
        """Check if item can be placed on hold"""
        state = cls.get_state(item.status)
        return state.can_hold()
    
    @classmethod
    def transition_to_loaned(cls, item):
        """Transition item to loaned state"""
        if not cls.can_checkout(item):
            raise ValueError(f"Cannot checkout item in {item.status} state")
        item.status = BookItemStatus.LOANED.value
    
    @classmethod
    def transition_to_available(cls, item):
        """Transition item to available state"""
        if not cls.can_return(item):
            raise ValueError(f"Cannot return item in {item.status} state")
        item.status = BookItemStatus.AVAILABLE.value
    
    @classmethod
    def transition_to_hold_shelf(cls, item):
        """Transition item to hold shelf state"""
        item.status = BookItemStatus.ON_HOLD_SHELF.value
    
    @classmethod
    def transition_to_lost(cls, item):
        """Transition item to lost state"""
        item.status = BookItemStatus.LOST.value
    
    @classmethod
    def transition_to_damaged(cls, item):
        """Transition item to damaged state"""
        item.status = BookItemStatus.DAMAGED.value
