from datetime import datetime
from typing import Any, Optional

from pydantic import BaseModel, Field

from .models import uid


class UserCreate(BaseModel):
    """校园身份注册：学校 + 专业 + 学号 + 姓名 + 班级 + 密码。"""
    school: str = Field(min_length=2, max_length=128)
    major: str = Field(min_length=2, max_length=128)
    student_id: str = Field(min_length=3, max_length=64)
    real_name: str = Field(min_length=2, max_length=64)
    class_name: str = Field(min_length=1, max_length=128)
    password: str = Field(min_length=6, max_length=128)


class UserLogin(BaseModel):
    """登录只认姓名 + 学号 + 密码。"""
    real_name: str
    student_id: str
    password: str


class UserOut(BaseModel):
    id: str
    username: str
    real_name: Optional[str] = None
    student_id: Optional[str] = None
    school: Optional[str] = None
    major: Optional[str] = None
    class_name: Optional[str] = None
    email: Optional[str] = None
    level: int
    exp: int
    total_study_seconds: int
    streak_days: int

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserOut


class ChapterOut(BaseModel):
    id: str
    code: str
    name: str
    description: str
    order_index: int
    kp_count: int = 0

    class Config:
        from_attributes = True


class KnowledgePointOut(BaseModel):
    id: str
    chapter_id: str
    code: str
    name: str
    difficulty: str
    summary: str
    core_concept_md: str
    explanation_md: str
    syntax_md: str
    examples_json: str
    line_explain_json: str
    common_errors_json: str
    confused_with_json: str
    applications_json: str
    related_kp_ids: str
    estimated_minutes: int
    order_index: int
    progress_status: str = "available"
    progress_pct: int = 0
    mastered: bool = False
    favorited: bool = False
    textbook_example_count: int = 0
    textbook_homework_count: int = 0
    textbook_example_titles: list[str] = Field(default_factory=list)

    class Config:
        from_attributes = True


class KPProgressIn(BaseModel):
    status: Optional[str] = None
    progress_pct: Optional[int] = None
    mastered: Optional[bool] = None


class FavoriteIn(BaseModel):
    target_type: str
    target_id: str


class QuestionOut(BaseModel):
    """题库题目输出。practice 接口可包含答案字段；exam 接口使用 ExamQuestionOut 白名单。"""
    id: str
    question_id: str
    chapter_id: str
    knowledge_point_id: str
    question_type: str
    difficulty: str
    question_content: str
    code_content: str
    options_json: str
    score: int
    tags_json: str
    source_type: str

    class Config:
        from_attributes = True


class ExamQuestionOut(BaseModel):
    """考试接口专用白名单：绝不暴露答案、解析、分值。"""
    id: str
    question_id: str
    question_type: str
    question_content: str
    code_content: str
    options_json: str

    class Config:
        from_attributes = True


class PracticeConfigIn(BaseModel):
    knowledge_point_ids: list[str] = Field(default_factory=list)
    chapter_ids: list[str] = Field(default_factory=list)
    difficulties: list[str] = Field(default_factory=list)
    question_types: list[str] = Field(default_factory=list)
    bank: str = ""  # 题库筛选：leetcode/专升本/本科/考研，空为不限
    region: str = ""  # 考区筛选，如「北京」
    school: str = ""  # 院校筛选，如「北京联合大学」
    count: int = Field(default=10, ge=1, le=200)
    time_limit_minutes: Optional[int] = None


class PracticeAnswerIn(BaseModel):
    question_id: str
    user_answer: str = ""
    time_spent_seconds: int = 0
    hint_level_used: int = 0
    viewed_answer: bool = False


class PracticeSubmitOut(BaseModel):
    session_id: str
    total_count: int
    correct_count: int
    accuracy: float
    exp_gained: int
    wrong_question_ids: list[str]
    unlocked_achievements: list[str] = Field(default_factory=list)


class HintOut(BaseModel):
    level: int
    content: str
    mode: str


class DashboardOut(BaseModel):
    user: UserOut
    total_practice: int
    total_exam: int
    avg_accuracy: float
    wrong_count: int
    studied_kp_count: int
    total_kp_count: int
    mastery_rate: float
    recent_records: list[dict[str, Any]]
    trend: list[dict[str, Any]]


class MessageOut(BaseModel):
    message: str
    id: Optional[str] = None


class AiChatIn(BaseModel):
    mode: str = Field(default="practice", pattern="^(practice|exam)$")
    question: Optional[str] = None
    code: Optional[str] = None
    error: Optional[str] = None
    topic: Optional[str] = None


class AiConfigIn(BaseModel):
    provider: str = "openai"
    model: str = ""
    base_url: str = ""
    api_key: str = ""


class CodeRunIn(BaseModel):
    code: str = Field(min_length=1, max_length=8000)
    stdin: str = ""


class CodeHintIn(BaseModel):
    """代码题三级提示：只给思路，不给完整答案。考试同样可用。"""
    question: str = Field(default="", max_length=6000)
    code: str = Field(default="", max_length=8000)
    level: int = Field(default=1, ge=1, le=3)
    question_type: str = Field(default="编程题", max_length=32)
    difficulty: str = Field(default="中等", max_length=16)


class ExamConfigIn(BaseModel):
    """考试配置。答案由服务端独立保存，配置接口不接受任何答案字段。"""
    name: str = Field(min_length=1, max_length=128)
    chapter_ids: list[str] = Field(default_factory=list)
    knowledge_point_ids: list[str] = Field(default_factory=list)
    difficulties: list[str] = Field(default_factory=list)
    question_types: list[str] = Field(default_factory=list)
    count: int = Field(default=10, ge=1, le=200)
    type_counts: dict[str, int] = Field(default_factory=dict)
    type_scores: dict[str, int] = Field(default_factory=dict)
    duration_minutes: int = Field(default=60, ge=1, le=600)
    total_score: Optional[int] = None
    bank: str = ""  # 专升本等专项题库组卷，空为不限
    region: str = ""  # 考区筛选，如「北京」
    school: str = ""  # 院校筛选，如「北京联合大学」


class ExamAnswerIn(BaseModel):
    question_id: str
    user_answer: str = ""


class ExamMarkIn(BaseModel):
    question_id: str
    marked: bool = True


class ExamSubmitOut(BaseModel):
    session_id: str
    total_score: int
    obtained_score: int
    correct_count: int
    total_count: int
    accuracy: float
    time_used_seconds: int
    exp_gained: int
    unlocked_achievements: list[str] = Field(default_factory=list)
