from abc import ABC, abstractmethod


class DatabaseAdapter(ABC):

    @abstractmethod
    def connect(self):
        pass

    @abstractmethod
    def close(self):
        pass

    @abstractmethod
    def point_lookup(self, user_id):
        pass

    @abstractmethod
    def traversal_1hop(self, user_id):
        pass

    @abstractmethod
    def traversal_2hop(self, user_id):
        pass

    @abstractmethod
    def traversal_3hop(self, user_id):
        pass

    @abstractmethod
    def aggregation(self):
        pass