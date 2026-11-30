import sys
from pathlib import Path

import pytest


PROJECT_ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(PROJECT_ROOT))

from experimental_integration.message_analysis_agent.agent import (
    IsolatedMessageAnalysisAgent,
)


def test_missing_candidate_path_fails_without_fallback(tmp_path):
    from experimental_integration.linear_svm_candidate.inference.adapter import LinearSVMCandidateAdapter
    from experimental_integration.linear_svm_candidate.inference.predictor import LinearSVMCandidate

    with pytest.raises(FileNotFoundError):
        LinearSVMCandidateAdapter(
            LinearSVMCandidate(model_path=tmp_path / "missing.joblib")
        )
