#!/usr/bin/env python
"""
MIT License - Copyright (c) 2026 Hassan Ali

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
"""

#!/usr/bin/env python
"""
Prompt Library v1.0 - Curated Prompts, Template System, Versioning.

Professional implementation of a prompt library system that supports:
- Curated prompt collection with categories and tags
- Template system with variable substitution
- Prompt versioning and history
- Prompt search and discovery
- Integration with agent workflows and tool calls
"""

import json
import os
import re
import time
import uuid
from collections import defaultdict
from dataclasses import asdict, dataclass, field
from enum import Enum
from threading import Lock
from typing import Any, Dict, List, Optional, Set, Tuple


class PromptCategory(Enum):
    """Enum representing prompt categories."""
    GENERAL = "general"
    CODE = "code"
    ANALYSIS = "analysis"
    CREATIVE = "creative"
    QUESTION_ANSWERING = "question_answering"
    SUMMARIZATION = "summarization"
    TRANSLATION = "translation"
    AGENT_COORDINATION = "agent_coordination"


class PromptVersionStatus(Enum):
    """Enum representing prompt version status."""
    DRAFT = "draft"
    ACTIVE = "active"
    DEPRECATED = "deprecated"
    ARCHIVED = "archived"


@dataclass
class PromptTemplate:
    """Represents a prompt template with variable substitution."""
    id: str
    name: str
    category: PromptCategory
    template: str
    description: str = ""
    version: str = "1.0.0"
    status: PromptVersionStatus = PromptVersionStatus.ACTIVE
    tags: List[str] = field(default_factory=list)
    variables: List[str] = field(default_factory=list)
    created_at: float = field(default_factory=time.time)
    updated_at: float = field(default_factory=time.time)
    parent_id: Optional[str] = None


@dataclass
class PromptVersion:
    """Represents a specific version of a prompt."""
    version: str
    template: str
    changed_by: str
    changed_at: float
    change_reason: str
    is_active: bool = False


@dataclass
class Prompt:
    """Represents a curated prompt with full metadata."""
    id: str
    name: str
    category: PromptCategory
    templates: List[PromptTemplate] = field(default_factory=list)
    versions: List[PromptVersion] = field(default_factory=list)
    description: str = ""
    usage_count: int = 0
    last_used: Optional[float] = None
    tags: List[str] = field(default_factory=list)


class PromptLibrary:
    """
    Professional Prompt Library implementation supporting:
    - Curated prompt collection with categories and tags
    - Template system with variable substitution
    - Prompt versioning and history
    - Prompt search and discovery
    - Integration with agent workflows
    """

    def __init__(self):
        self.prompts: Dict[str, Prompt] = {}
        self.prompt_index: Dict[str, List[str]] = defaultdict(list)
        self.tag_index: Dict[str, List[str]] = defaultdict(list)
        self._lock = Lock()

    def create_prompt(self, name: str, category: PromptCategory, template: str,
                     description: str = "", tags: Optional[List[str]] = None) -> str:
        """Create a new prompt and return its ID."""
        prompt_id = str(uuid.uuid4())
        template_id = str(uuid.uuid4())
        variables = re.findall(r"\{(\w+)\}", template)

        template_obj = PromptTemplate(
            id=template_id,
            name=name + " Template",
            category=category,
            template=template,
            description=description,
            tags=tags or [],
            variables=variables,
        )

        prompt = Prompt(
            id=prompt_id,
            name=name,
            category=category,
            templates=[template_obj],
            description=description,
            tags=tags or [],
        )

        self.prompts[prompt_id] = prompt
        self.prompt_index[category.value].append(prompt_id)
        for tag in (tags or []):
            self.tag_index[tag.lower()].append(prompt_id)

        return prompt_id

    def get_prompt(self, prompt_id: str) -> Optional[Prompt]:
        return self.prompts.get(prompt_id)

    def substitute_template(self, prompt_id: str, variables: Dict[str, str]) -> Optional[str]:
        prompt = self.get_prompt(prompt_id)
        if not prompt or not prompt.templates:
            return None
        template = prompt.templates[0]
        result = template.template
        for var_name in template.variables:
            if var_name in variables:
                value = variables[var_name]
                result = result.replace("{" + var_name + "}", str(value))
            else:
                result = result.replace("{" + var_name + "}", "{" + var_name + "}")
        return result

    def search_prompts(self, query: str, category: Optional[PromptCategory] = None,
                       tag: Optional[str] = None) -> List[Prompt]:
        results = set()
        if category:
            category_ids = self.prompt_index.get(category.value, [])
            results.update(category_ids)
        else:
            results.update(list(self.prompts.keys()))
        if tag:
            tag_ids = self.tag_index.get(tag.lower(), [])
            results.update(tag_ids)
        if not tag and not category:
            pass
        if tag and category:
            category_ids = self.prompt_index.get(category.value, [])
            results = results.intersection(category_ids)
        matching = []
        for prompt_id in results:
            prompt = self.prompts.get(prompt_id)
            if prompt:
                query_lower = query.lower()
                matches_name = query_lower in prompt.name.lower()
                matches_description = query_lower in prompt.description.lower() if prompt.description else False
                matches_tags = any(query_lower in t.lower() for t in prompt.tags)
                matches_query = matches_name or matches_description or matches_tags
                if matches_query:
                    matching.append(prompt)
        matching.sort(key=lambda p: p.usage_count, reverse=True)
        return matching

    def record_prompt_usage(self, prompt_id: str) -> None:
        prompt = self.get_prompt(prompt_id)
        if prompt:
            prompt.usage_count += 1
            prompt.last_used = time.time()

    def render_prompt(self, prompt_id: str, **variables) -> Optional[str]:
        prompt = self.get_prompt(prompt_id)
        if not prompt or not prompt.templates:
            return None
        var_dict = dict(variables)
        result = self.substitute_template(prompt_id, var_dict)
        self.record_prompt_usage(prompt_id)
        return result

    def create_prompt_version(self, prompt_id: str, new_template: str,
                             changed_by: str, change_reason: str) -> Optional[str]:
        prompt = self.get_prompt(prompt_id)
        if not prompt:
            return None
        current_template = prompt.templates[0] if prompt.templates else None
        template_id = str(uuid.uuid4())
        variables = re.findall(r"\{(\w+)\}", new_template)
        new_template_obj = PromptTemplate(
            id=template_id,
            name=prompt.name + " Template v" + str(len(prompt.versions) + 1),
            category=prompt.category,
            template=new_template,
            description=prompt.description,
            version=new_template_obj.version if new_template_obj else "1.0.0",
            status=PromptVersionStatus.ACTIVE,
            tags=current_template.tags if current_template else [],
            variables=variables,
            parent_id=current_template.id if current_template else None,
            created_at=time.time(),
            updated_at=time.time(),
        )
        prompt.templates.append(new_template_obj)
        version = PromptVersion(
            version=new_template_obj.version,
            template=new_template,
            changed_by=changed_by,
            changed_at=time.time(),
            change_reason=change_reason,
            is_active=False,
        )
        prompt.versions.append(version)
        for t in prompt.templates[:-1]:
            t.status = PromptVersionStatus.DEPRECATED
        return prompt_id

    def list_prompts(self, category: Optional[PromptCategory] = None,
                     tag: Optional[str] = None) -> List[Prompt]:
        prompt_ids = self.search_prompts("", category, tag)
        prompt_id_list = [p.id for p in prompt_ids if p and p.id in self.prompts]
        return [self.prompts[pid] for pid in prompt_id_list]

    def get_prompt_stats(self, prompt_id: str) -> Optional[dict]:
        prompt = self.get_prompt(prompt_id)
        if not prompt:
            return None
        return {
            "id": prompt.id,
            "name": prompt.name,
            "category": prompt.category.value,
            "usage_count": prompt.usage_count,
            "last_used": prompt.last_used,
            "template_count": len(prompt.templates),
            "version_count": len(prompt.versions),
            "tags": prompt.tags,
        }

    def _log(self, message: str, source: str = "prompt_library"):
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        print("[%s] [%s] %s" % (timestamp, source, message))


if __name__ == "__main__":
    print("=== Prompt Library Test ===")

    library = PromptLibrary()

    code_prompt_id = library.create_prompt(
        name="Code Review Prompt",
        category=PromptCategory.CODE,
        template="""Review the following {language} code for quality and best practices:

```{language}
{code_snippet}
```

Please provide:
1. **Strengths**: What works well
2. **Issues**: Problems or potential bugs
3. **Suggestions**: Specific improvements with code examples
4. **Refactoring**: Opportunities for cleaner implementation

Focus on readability, maintainability, and performance optimization.
""",
        description="Code review and quality assessment prompt",
        tags=["code", "review", "quality", "refactoring"]
    )
    print("Created code review prompt: " + code_prompt_id + "\n")

    analysis_prompt_id = library.create_prompt(
        name="Data Analysis Prompt",
        category=PromptCategory.ANALYSIS,
        template="""Analyze the following dataset and provide insights:

**Dataset Overview:**
- Rows: {num_rows}
- Columns: {num_columns}
- Data types: {data_types}

**Key Metrics:**
- Mean/Average: {metric_mean}
- Median: {metric_median}
- Standard Deviation: {metric_std}

**Findings:**
1. Notable patterns or trends
2. Outliers detected: {outliers}
3. Correlations: {correlations}
4. Anomalies: {anomalies}

**Recommendations:**
- {recommendations}

Format as a structured report with headings and bullet points.
""",
        description="Data analysis and insights generation prompt",
        tags=["analysis", "data", "insights", "report"]
    )
    print("Created analysis prompt: " + analysis_prompt_id + "\n")

    general_prompt_id = library.create_prompt(
        name="Assistant Prompt",
        category=PromptCategory.GENERAL,
        template="You are {personality} assistant. Help the user with: {task_description}.\n\nUser request: {user_query}\n\nProvide a helpful, accurate response following the assistant's guidelines.",
        description="General purpose assistant prompt",
        tags=["assistant", "general", "helpful"]
    )
    print("Created general assistant prompt: " + general_prompt_id + "\n")

    print("Testing template substitution...")
    code_prompt = library.get_prompt(code_prompt_id)
    if code_prompt:
        substituted = library.substitute_template(code_prompt_id, {
            "language": "Python",
            "code_snippet": "def hello():\n    print('Hello, World!')"
        })
        print("Code prompt with substitution:")
        print(substituted[:200] + "...")
    print()

    print("Searching prompts with tag 'code'...")
    search_results = library.search_prompts("code", tag="code")
    print("Found " + str(len(search_results)) + " result(s)")
    for r in search_results[:2]:
        print(" - " + r.name + " (" + r.category.value + ")")
    print()

    print("Rendering general assistant prompt...")
    rendered = library.render_prompt(general_prompt_id, personality="helpful", task_description="code review", user_query="review this python code")
    if rendered:
        print("Rendered:")
        print(rendered)
    print()

    print("Creating version of code review prompt...")
    library.create_prompt_version(
        prompt_id=code_prompt_id,
        new_template="""Review the following {language} code for security vulnerabilities:

```{language}
{code_snippet}
```

Please identify:
1. **Security issues**: SQL injection, XSS, authentication bypass, etc.
2. **Risk level**: Low/Medium/High for each issue
3. **Fixes**: Specific code changes to mitigate risks
4. **Best practices**: Security recommendations

Focus on OWASP Top 10 and common Python security issues.
""",
        changed_by="test_user",
        change_reason="Add security-focused code review"
    )
    print("Created new version\n")

    stats = library.get_prompt_stats(code_prompt_id)
    print("Prompt stats: " + str(stats))

    print("\nListing all prompts...")
    all_prompts = library.list_prompts()
    print("Total prompts: " + str(len(all_prompts)))
    for p in all_prompts:
        print(" - " + p.name + " (" + p.category.value + "), usages: " + str(p.usage_count))

    print("\n=== Prompt Library Test Complete ===")