from __future__ import annotations
from dataclasses import dataclass
from app.agents.alternative_data_agent import AlternativeDataAgent
from app.agents.consent_agent import ConsentAgent
from app.agents.decision_agent import DecisionAgent
from app.agents.explanation_agent import ExplanationAgent
from app.agents.feature_agent import FeatureEngineeringAgent
from app.agents.fraud_agent import FraudDetectionAgent
from app.agents.privacy_agent import PrivacyAgent
from app.agents.risk_agent import RiskPredictionAgent
from app.agents.validation_agent import ValidationAgent
from app.services.ai_service import AiDecision, UnderwritingInput

@dataclass(frozen=True)
class AgentRunResult:
    assessment: AiDecision
    narrative: str
    narrative_source: str
    stages: list[tuple[str, dict[str, object]]]

class ManagerAgent:
    def run(self, profile: UnderwritingInput) -> AgentRunResult:
        stages = []
        for agent in (ConsentAgent(), ValidationAgent(), PrivacyAgent(), FeatureEngineeringAgent(), AlternativeDataAgent()):
            stages.append((agent.name, agent.run() if agent.name == "consent" else agent.run(profile)))
        assessment = RiskPredictionAgent().run(profile)
        stages.append(("risk_prediction", {"status": "completed", "risk_score": assessment.risk_score}))
        stages.append((FraudDetectionAgent.name, FraudDetectionAgent().run(assessment)))
        narrative, source = ExplanationAgent().run(profile, assessment)
        stages.append((ExplanationAgent.name, {"status": "completed", "source": source}))
        stages.append((DecisionAgent.name, DecisionAgent().run(assessment)))
        return AgentRunResult(assessment, narrative, source, stages)
