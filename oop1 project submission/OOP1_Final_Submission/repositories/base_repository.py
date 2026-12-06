from abc import ABC, abstractmethod

class BaseRepository(ABC):
    @abstractmethod
    def save(self, data):
        raise NotImplementedError

    @abstractmethod
    def get_all(self):
        raise NotImplementedError

    @abstractmethod
    def delete(self, record_id):
        raise NotImplementedError
