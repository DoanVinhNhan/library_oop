from abc import ABC, abstractmethod
from app.models.daos.catalog_dao import BiblioDAO

class ISearchStrategy(ABC):
    @abstractmethod
    def search(self, query):
        pass

class TitleSearchStrategy(ISearchStrategy):
    def __init__(self):
        self.dao = BiblioDAO()

    def search(self, query):
        return self.dao.find_by_title(query)

class AuthorSearchStrategy(ISearchStrategy):
    def __init__(self):
        self.dao = BiblioDAO()

    def search(self, query):
        return self.dao.find_by_author(query)

class SearchContext:
    def __init__(self, strategy: ISearchStrategy):
        self._strategy = strategy

    def set_strategy(self, strategy: ISearchStrategy):
        self._strategy = strategy

    def execute_search(self, query):
        return self._strategy.search(query)
