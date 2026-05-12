from app.agents.assessment_agent import AssessmentAgent
from app.agents.course_agent import CourseAgent
from app.agents.path_agent import PathAgent
from app.agents.profile_agent import ProfileAgent
from app.agents.resource_agent import ResourceAgent
from app.agents.safety_agent import SafetyAgent
from app.knowledge.repository import CourseRepository
from app.llm.factory import create_llm_provider
from app.models.schemas import AgentRun, AgentStep, GenerateResponse


class LearningOrchestrator:
    def __init__(
        self,
        profile_agent: ProfileAgent,
        course_agent: CourseAgent,
        resource_agent: ResourceAgent,
        path_agent: PathAgent,
        assessment_agent: AssessmentAgent,
        safety_agent: SafetyAgent,
    ):
        self.profile_agent = profile_agent
        self.course_agent = course_agent
        self.resource_agent = resource_agent
        self.path_agent = path_agent
        self.assessment_agent = assessment_agent
        self.safety_agent = safety_agent

    @classmethod
    def create_demo(cls) -> "LearningOrchestrator":
        repository = CourseRepository.from_default()
        return cls(
            profile_agent=ProfileAgent(),
            course_agent=CourseAgent(repository),
            resource_agent=ResourceAgent(create_llm_provider()),
            path_agent=PathAgent(),
            assessment_agent=AssessmentAgent(),
            safety_agent=SafetyAgent(),
        )

    def generate(self, message: str) -> GenerateResponse:
        profile = self.profile_agent.extract(message)
        context = self.course_agent.match(profile, message)
        resources = self.resource_agent.generate(profile, context)
        learning_path = self.path_agent.plan(profile, context, resources)
        safety = self.safety_agent.review(resources)
        run = AgentRun(
            run_id="run_demo_001",
            status="completed",
            steps=[
                AgentStep(
                    agent="画像智能体",
                    status="completed",
                    summary="识别学生画像",
                    input_summary=message,
                    output_summary=f"{profile.knowledge_level}，薄弱点：{'、'.join(profile.weak_points) or '待补充'}",
                ),
                AgentStep(
                    agent="课程理解智能体",
                    status="completed",
                    summary="匹配课程知识点",
                    input_summary="画像与学习目标",
                    output_summary=context.topic.name,
                ),
                AgentStep(
                    agent="资源生成智能体",
                    status="completed",
                    summary="生成 5 类学习资源",
                    input_summary=context.topic.name,
                    output_summary="讲解文档、思维导图、练习题、拓展阅读、代码实验",
                ),
                AgentStep(
                    agent="路径规划智能体",
                    status="completed",
                    summary="生成个性化学习路径",
                    input_summary="画像、资源包与先修关系",
                    output_summary=f"{len(learning_path.nodes)} 个路径节点",
                ),
                AgentStep(
                    agent="评估反馈智能体",
                    status="completed",
                    summary="准备测评反馈规则",
                    input_summary="练习题与画像",
                    output_summary="测评后更新薄弱点",
                ),
                AgentStep(
                    agent="安全校验智能体",
                    status="completed",
                    summary="检查生成内容可信性",
                    input_summary="资源包",
                    output_summary=safety.status,
                ),
            ],
        )
        return GenerateResponse(
            profile=profile,
            run=run,
            resources=resources,
            learning_path=learning_path,
            safety=safety,
        )
