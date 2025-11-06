# Copyright 2025 RTLMeter contributors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.
#
# SPDX-License-Identifier: Apache-2.0

import itertools
import json
import os
from typing import Final, List, Tuple

from rtlmeter.cgraph import CGraph, CNode
from rtlmeter.descriptors import CompileDescriptor, ExecuteDescriptor
from rtlmeter.runcmd import runcmd
from rtlmeter.tool import Tool

flatten = itertools.chain.from_iterable


def compile( cgraph: CGraph, descr: CompileDescriptor, compileDir: str, extraArgs: List[str]) -> Tuple[CNode, CNode]:
    verilateNode = _static_elab(cgraph, descr, compileDir, extraArgs)
    return verilateNode, verilateNode

def _static_elab(cgraph: CGraph, descr: CompileDescriptor, compileDir: str, extraArgs: List[str]) -> CNode:
    step = "static-elab"

    def job() -> bool:
        cmd = ["slang"]
        # Top module
        cmd.extend(["--top", descr.topModule])
        if descr.verilogIncludeFiles:
            cmd.append(f"+incdir+verilogIncludeFiles")
        for k, v in sorted(descr.verilogDefines.items()):
            cmd.append(f"+define+{k}={v}")
        # File list (via -f to save space on the command line)
        fileList = "filelist"
        with open(fileList, "w", encoding="utf-8") as fd:
            for fileName in descr.verilogSourceFiles:
                fd.write(f"verilogSourceFiles/{os.path.basename(fileName)}\n")
        cmd.extend(["-f", fileList])
        # Extra options from descriptor
        cmd.extend(descr.slangArgs)
        # Extra optoins from command line
        cmd.extend(extraArgs)
        # Run it
        if runcmd(cmd, step):
            # On successfull run, gather some metrics
            with open(f"_{step}/time.json", "r", encoding="utf-8") as fd:
                tData = json.load(fd)
            data = {descr.case: {step: tData}}
            with open(f"_{step}/metrics.json", "w", encoding="utf-8") as fd:
                json.dump(data, fd)
            return True
        # Command failed
        return False

    return cgraph.addNode(f"{descr.case} - Static Elaboration", compileDir, step, job)

def execute(cgraph: CGraph, descr: ExecuteDescriptor, compileDir: str, executeDir: str, extraArgs: List[str]) -> Tuple[CNode, CNode]:
    step = "execute"
    node = cgraph.addNode(f"{descr.case} - Simulation", executeDir, step, lambda: True)
    return node, node
