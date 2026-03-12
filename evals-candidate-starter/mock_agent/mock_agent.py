import shutil
import time
from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod
from enum import Enum
from pathlib import Path


class FileType(Enum):
    TRIAL_BALANCE = "trial_balance"
    FIXED_ASSETS = "fixed_assets"


@dataclass
class AgentResult:
    output_file_path: str
    cost_usd: float
    duration_seconds: float
    trace: List[Dict[str, Any]]
    metadata: Optional[Dict[str, Any]] = None


class ModusDataAgent(ABC):
    def __init__(self, model: str = "modus-clean-v1"):
        self.model = model

    @abstractmethod
    def run_agent(
        self,
        input_file_path: str,
        output_file_path: str,
        file_type: FileType,
        prompt: str,
        tools: List[Dict[str, Any]],
    ) -> AgentResult:
        """
        The black box: Translates messy inputs into standardized financial outputs.

        Args:
            input_file_path: Path to the messy input file
            output_file_path: Path where the cleaned output should be written
            file_type: Type of financial document (trial_balance or fixed_assets)
            prompt: Instructions for the agent
            tools: Available tools for the agent to use

        Returns:
            AgentResult with output path, cost, duration, and execution trace
        """
        pass


# Directory containing this module
_MODULE_DIR = Path(__file__).parent


class MockModusAgent(ModusDataAgent):
    """
    Mock implementation that simulates agent behavior by copying pre-defined outputs.

    The mock agent uses a mock_source file (co-located with the input) to simulate
    what a real agent would produce. This allows testing the evaluation framework
    without running the actual agent.
    """

    def __init__(self, model: str = "modus-clean-v1"):
        super().__init__(model)

    def run_agent(
        self,
        input_file_path: str,
        output_file_path: str,
        file_type: FileType,
        prompt: str,
        tools: List[Dict[str, Any]],
    ) -> AgentResult:
        start_time = time.time()

        # Derive mock source path from input path
        # Mock outputs live in mock_data/ directory relative to this module
        # e.g., data/trial_balance/tb_001/input.csv -> mock_agent/mock_data/trial_balance/tb_001/output.csv
        input_path = Path(input_file_path)
        case_id = input_path.parent.name  # e.g., "tb_001" or "fa_001"
        mock_source_path = _MODULE_DIR / "mock_data" / file_type.value / case_id / "output.csv"

        if not mock_source_path.exists():
            raise FileNotFoundError(
                f"Mock source file not found: {mock_source_path}. "
                f"Each test case needs an output.csv in the mock_data/ directory."
            )

        # Ensure output directory exists
        output_path = Path(output_file_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Copy mock source to output path (simulating agent writing output)
        shutil.copy(mock_source_path, output_file_path)

        # Simulate processing time
        time.sleep(0.4)

        return AgentResult(
            output_file_path=output_file_path,
            cost_usd=0.03,
            duration_seconds=time.time() - start_time,
            trace=[
                {"step": 1, "action": "parse_instructions", "prompt_len": len(prompt)},
                {
                    "step": 2,
                    "action": "tool_selection",
                    "tools_provided": [t["name"] for t in tools],
                },
                {"step": 3, "action": "generate_output", "source": str(mock_source_path)},
            ],
        )
