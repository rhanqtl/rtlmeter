from abc import ABCMeta, abstractmethod
from typing import List, Tuple

from rtlmeter.cgraph import CGraph, CNode
from rtlmeter.descriptors import CompileDescriptor, ExecuteDescriptor


class Tool(metaclass=ABCMeta):
    @abstractmethod
    def compile(self, cgraph: CGraph, descr: CompileDescriptor, compileDir: str, extraArgs: List[str]) -> Tuple[CNode, CNode]:
        pass

    @abstractmethod
    def execute(self, cgraph: CGraph, descr: ExecuteDescriptor, compileDir: str, executeDir: str, extraArgs: List[str]) -> Tuple[CNode, CNode]:
        pass
