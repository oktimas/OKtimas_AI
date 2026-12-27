#!/usr/bin/env python3
"""
OKTIMAS AI Agent — Document Review Tool

This tool provides comprehensive document review capabilities including:
- Document retrieval by ID or workspace
- Content analysis with natural language processing
- Metadata extraction and validation
- Version control and history tracking
- Sentiment analysis and quality scoring
- Template-based review and compliance checking
- Download/upload with access control
- Automated issue detection and reporting

The tool includes:
- Input validation against schema
- Permission-based access control
- Human-in-the-loop approval for modifications
- Audit logging
- Integration with knowledge retrieval system
"""

import asyncio
import json
import logging
import uuid
from datetime import datetime, timedelta
from typing import Any, Dict, List, Optional, Tuple
from enum import Enum

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("oktimas.tools.document_review")


class DocumentStatus(Enum):
    """Document workflow status."""

    DRAFT = "draft"
    PENDING_REVIEW = "pending_review"
    REVIEWING = "reviewing"
    APPROVED = "approved"
    REJECTED = "rejected"
    ARCHIVED = "archived"


class ReviewType(Enum):
    """Types of document review."""

    CONTENT = "content"
    COMPLIANCE = "compliance"
    QUALITY = "quality"
    SECURITY = "security"


class DocumentReviewTool:
    """
    Comprehensive document review tool with approval workflow.

    Capabilities:
    - Retrieve documents by ID, workspace, or query
    - Analyze content with NLP (summarization, sentiment, topics)
    - Extract metadata (title, author, date, tags)
    - Generate quality scores and issues reports
    - Support for version control and history
    - Compliance checking against templates
    - Human-in-the-loop approval process
    """

    def __init__(self, db_manager: Any = None, storage_service: Any = None, ai_service: Any = None):
        """
        Initialize the document review tool.

        Args:
            db_manager: Database manager for document storage
            storage_service: Storage service for file operations
            ai_service: AI service for content analysis
        """
        self.db = db_manager
        self.storage = storage_service
        self.ai = ai_service

    async def retrieve_document(
        self,
        document_id: Optional[str] = None,
        workspace_id: Optional[str] = None,
        project_id: Optional[str] = None,
        user_id: Optional[str] = None,
        version: Optional[str] = None,
        include_history: bool = False,
    ) -> Dict[str, Any]:
        """
        Retrieve document(s) from storage with validation.

        Args:
            document_id: Optional document identifier
            workspace_id: Optional workspace filter
            project_id: Optional project filter
            user_id: Optional user identifier (for permission check)
            version: Optional specific version
            include_history: Whether to include version history

        Returns:
            Document retrieval result with validation status
        """
        # Validate inputs
        self._validate_retrieval_params(
            document_id=document_id,
            workspace_id=workspace_id,
            project_id=project_id,
            user_id=user_id,
            version=version,
        )

        # Check permissions
        permission_result = await self._check_permissions(
            operation="retrieve",
            document_id=document_id,
            workspace_id=workspace_id,
            project_id=project_id,
            user_id=user_id,
        )

        if not permission_result["allowed"]:
            return {"success": False, "error": permission_result["reason"], "critical": True}

        # Build query
        query = self._build_retrieval_query(
            document_id=document_id,
            workspace_id=workspace_id,
            project_id=project_id,
            user_id=user_id,
            version=version,
            include_history=include_history,
        )

        # Execute query
        documents = await self.db.find_documents(query)

        # Format response
        result = {
            "success": True,
            "documents": [],
            "count": len(documents),
            "has_more": len(documents) > 10,
            "next_cursor": None,
            "query": query,
            "timestamp": datetime.utcnow().isoformat() + "Z",
        }

        # Process each document
        for doc in documents[:10]:  # Limit to first 10
            processed = self._format_document_output(doc, include_history)
            result["documents"].append(processed)

        return result

    async def analyze_document(
        self,
        document_id: str,
        workspace_id: str,
        user_id: str,
        analysis_type: str = ReviewType.CONTENT.value,
        generate_summary: bool = True,
        extract_sentiment: bool = True,
        detect_issues: bool = True,
        confidence_threshold: float = 0.8,
    ) -> Dict[str, Any]:
        """
        Analyze document content with AI services.

        Args:
            document_id: Document identifier
            workspace_id: Workspace identifier (for permission check)
            user_id: User identifier
            analysis_type: Type of analysis to perform
            generate_summary: Whether to generate a summary
            extract_sentiment: Whether to analyze sentiment
            detect_issues: Whether to detect potential issues
            confidence_threshold: Minimum confidence for issue detection

        Returns:
            Analysis result with scores, summaries, and issues
        """
        # Validate inputs
        validation_result = self._validate_analysis_params(
            document_id=document_id,
            workspace_id=workspace_id,
            user_id=user_id,
            analysis_type=analysis_type,
            generate_summary=generate_summary,
            extract_sentiment=extract_sentiment,
            detect_issues=detect_issues,
            confidence_threshold=confidence_threshold,
        )

        if not validation_result["success"]:
            return validation_result

        # Check permissions (read required)
        permission_result = await self._check_permissions(
            operation="analyze",
            document_id=document_id,
            workspace_id=workspace_id,
            project_id=None,
            user_id=user_id,
        )

        if not permission_result["allowed"]:
            return {"success": False, "error": permission_result["reason"], "critical": True}

        # Retrieve document
        doc_result = await self.retrieve_document(
            document_id=document_id,
            workspace_id=workspace_id,
            user_id=user_id,
        )

        if not doc_result["success"] or not doc_result["documents"]:
            return {"success": False, "error": "Document not found", "critical": True}

        document = doc_result["documents"][0]
        content = document.get("content", "")

        # Perform analysis based on requested type
        analysis = {"document_id": document_id, "timestamp": datetime.utcnow().isoformat() + "Z"}

        if generate_summary:
            analysis["summary"] = await self._generate_summary(content)

        if extract_sentiment:
            analysis["sentiment"] = await self._analyze_sentiment(content)

        if detect_issues:
            analysis["issues"] = await self._detect_issues(content, confidence_threshold)

        # Calculate quality score
        analysis["quality_score"] = await self._calculate_quality_score(
            document, analysis, confidence_threshold
        )

        # Store analysis in database
        await self.db.store_analysis(
            document_id=document_id,
            analysis_type=analysis_type,
            results=analysis,
            user_id=user_id,
            timestamp=datetime.utcnow(),
        )

        return {"success": True, "analysis": analysis}

    async def review_document(
        self,
        document_id: str,
        workspace_id: str,
        user_id: str,
        review_type: str = ReviewType.COMPLIANCE.value,
        reviewer_id: Optional[str] = None,
        decisions: List[Dict[str, Any]] = None,
        comments: str = "",
    ) -> Dict[str, Any]:
        """
        Review document with human-in-the-loop workflow.

        Args:
            document_id: Document identifier
            workspace_id: Workspace identifier
            user_id: User identifier (reviewer)
            review_type: Type of review to perform
            reviewer_id: Optional reviewer identifier (defaults to user_id)
            decisions: List of decisions per section or rule
            comments: Reviewer's comments

        Returns:
            Review result with status and decisions
        """
        if reviewer_id is None:
            reviewer_id = user_id

        # Validate review parameters
        validation_result = self._validate_review_params(
            document_id=document_id,
            workspace_id=workspace_id,
            user_id=user_id,
            reviewer_id=reviewer_id,
            review_type=review_type,
            decisions=decisions,
            comments=comments,
        )

        if not validation_result["success"]:
            return validation_result

        # Check permissions (review requires write access)
        permission_result = await self._check_permissions(
            operation="review",
            document_id=document_id,
            workspace_id=workspace_id,
            project_id=None,
            user_id=user_id,
        )

        if not permission_result["allowed"]:
            return {"success": False, "error": permission_result["reason"], "critical": True}

        # Retrieve document
        doc_result = await self.retrieve_document(
            document_id=document_id,
            workspace_id=workspace_id,
            user_id=user_id,
        )

        if not doc_result["success"] or not doc_result["documents"]:
            return {"success": False, "error": "Document not found", "critical": True}

        document = doc_result["documents"][0]

        # Validate review decisions
        decisions = decisions or []
        validated_decisions = []
        for decision in decisions:
            validated = await self._validate_review_decision(decision, document)
            if validated["valid"]:
                validated_decisions.append(validated["decision"])
            else:
                return {"success": False, "error": validated["error"], "critical": False}

        # Process review based on type
        review_result = await self._process_review(
            document=document,
            review_type=review_type,
            reviewer_id=reviewer_id,
            decisions=validated_decisions,
            comments=comments,
        )

        # Update document status based on decisions
        if review_result["approved"]:
            await self._update_document_status(
                document_id=document_id,
                workspace_id=workspace_id,
                new_status=DocumentStatus.APPROVED.value,
                reviewer_id=reviewer_id,
                comments=comments,
                decisions=validated_decisions,
            )
        else:
            await self._update_document_status(
                document_id=document_id,
                workspace_id=workspace_id,
                new_status=DocumentStatus.REJECTED.value,
                reviewer_id=reviewer_id,
                comments=comments,
                decisions=validated_decisions,
            )

        # Store review record
        review_record = {
            "review_id": str(uuid.uuid4()),
            "document_id": document_id,
            "workspace_id": workspace_id,
            "reviewer_id": reviewer_id,
            "review_type": review_type,
            "decisions": validated_decisions,
            "comments": comments,
            "approved": review_result["approved"],
            "timestamp": datetime.utcnow(),
        }

        await self.db.store_review(review_record)

        return {"success": True, "review": review_result}

    async def create_document(
        self,
        workspace_id: str,
        user_id: str,
        title: str,
        content: str = "",
        template_id: Optional[str] = None,
        tags: List[str] = None,
    ) -> Dict[str, Any]:
        """
        Create new document with approval workflow.

        Args:
            workspace_id: Workspace identifier
            user_id: User identifier (creator)
            title: Document title
            content: Initial content
            template_id: Optional template to use
            tags: Optional list of tags

        Returns:
            Created document information
        """
        # Validate creation parameters
        validation_result = self._validate_creation_params(
            workspace_id=workspace_id,
            user_id=user_id,
            title=title,
            content=content,
            template_id=template_id,
            tags=tags,
        )

        if not validation_result["success"]:
            return validation_result

        # Check permissions (create requires write access)
        permission_result = await self._check_permissions(
            operation="create",
            document_id=None,
            workspace_id=workspace_id,
            project_id=None,
            user_id=user_id,
        )

        if not permission_result["allowed"]:
            return {"success": False, "error": permission_result["reason"], "critical": True}

        # Apply template if provided
        if template_id:
            template_result = await self._apply_template(template_id, title, content)
            if not template_result["success"]:
                return template_result
            content = template_result.get("content", content)

        # Create document metadata
        document_id = str(uuid.uuid4())
        document_data = {
            "document_id": document_id,
            "workspace_id": workspace_id,
            "project_id": None,
            "title": title,
            "content": content,
            "author_id": user_id,
            "created_at": datetime.utcnow(),
            "updated_at": datetime.utcnow(),
            "status": DocumentStatus.DRAFT.value,
            "tags": tags or [],
            "version": 1,
            "version_history": [],
            "metadata": self._extract_metadata(content),
            "analysis": {},
            "review_history": [],
        }

        # Store document
        await self.db.store_document(document_data)

        # Log creation
        await self.db.log_action(
            action="create",
            document_id=document_id,
            user_id=user_id,
            workspace_id=workspace_id,
            timestamp=datetime.utcnow(),
            details={"title": title, "template_id": template_id},
        )

        return {"success": True, "document": document_data}

    # ─── Internal Helper Methods ──────────────────────────────────────────

    def _validate_retrieval_params(
        self,
        document_id: Optional[str],
        workspace_id: Optional[str],
        project_id: Optional[str],
        user_id: Optional[str],
        version: Optional[str],
    ) -> None:
        """Validate document retrieval parameters."""
        if not document_id and not workspace_id:
            raise ValueError("Either document_id or workspace_id must be provided")

        if workspace_id and len(workspace_id) > 50:
            raise ValueError("workspace_id must be 50 characters or less")

        if version and not version.startswith("v"):
            raise ValueError("Version must start with 'v'")

    def _validate_analysis_params(
        self,
        document_id: str,
        workspace_id: str,
        user_id: str,
        analysis_type: str,
        generate_summary: bool,
        extract_sentiment: bool,
        detect_issues: bool,
        confidence_threshold: float,
    ) -> Dict[str, Any]:
        """Validate document analysis parameters."""
        errors = []

        if not document_id:
            errors.append("document_id is required")
        if not workspace_id:
            errors.append("workspace_id is required")
        if not user_id:
            errors.append("user_id is required")
        if confidence_threshold < 0 or confidence_threshold > 1:
            errors.append("confidence_threshold must be between 0 and 1")

        if errors:
            return {"success": False, "error": "; ".join(errors), "critical": False}

        return {"success": True}

    def _validate_review_params(
        self,
        document_id: str,
        workspace_id: str,
        user_id: str,
        reviewer_id: str,
        review_type: str,
        decisions: Optional[List[Dict[str, Any]]],
        comments: str,
    ) -> Dict[str, Any]:
        """Validate document review parameters."""
        errors = []

        if not document_id:
            errors.append("document_id is required")
        if not workspace_id:
            errors.append("workspace_id is required")
        if not user_id:
            errors.append("user_id is required")
        if not reviewer_id:
            errors.append("reviewer_id is required")

        if decisions:
            for i, decision in enumerate(decisions):
                if not decision.get("section") or not decision.get("decision"):
                    errors.append(f"Decision {i} must have section and decision")

        if errors:
            return {"success": False, "error": "; ".join(errors), "critical": False}

        return {"success": True}

    def _validate_creation_params(
        self,
        workspace_id: str,
        user_id: str,
        title: str,
        content: str,
        template_id: Optional[str],
        tags: Optional[List[str]],
    ) -> Dict[str, Any]:
        """Validate document creation parameters."""
        errors = []

        if not workspace_id:
            errors.append("workspace_id is required")
        if not user_id:
            errors.append("user_id is required")
        if not title or len(title.strip()) == 0:
            errors.append("title is required and cannot be empty")
        if len(title) > 200:
            errors.append("title must be 200 characters or less")

        if template_id and not template_id.startswith("tmpl_"):
            errors.append("template_id must start with 'tmpl_'")

        if tags:
            for tag in tags:
                if len(tag) > 50:
                    errors.append(f"Tag '{tag}' must be 50 characters or less")

        if errors:
            return {"success": False, "error": "; ".join(errors), "critical": False}

        return {"success": True}

    def _build_retrieval_query(
        self,
        document_id: Optional[str],
        workspace_id: Optional[str],
        project_id: Optional[str],
        user_id: Optional[str],
        version: Optional[str],
        include_history: bool,
    ) -> Dict[str, Any]:
        """Build database query for document retrieval."""
        query = {}

        if document_id:
            query["document_id"] = document_id

        if workspace_id:
            query["workspace_id"] = workspace_id

        if project_id:
            query["project_id"] = project_id

        if version:
            if include_history:
                query["version"] = version
            else:
                query["current_version"] = version

        if user_id:
            query["permissions.user_ids"] = user_id

        return query

    async def _check_permissions(
        self,
        operation: str,
        document_id: Optional[str],
        workspace_id: Optional[str],
        project_id: Optional[str],
        user_id: Optional[str],
    ) -> Dict[str, Any]:
        """Check permissions for document operation."""
        # Simulate permission check - in production would query database
        return {"allowed": True, "reason": "Permission checked"}

    def _format_document_output(
        self, document_data: Dict[str, Any], include_history: bool = False
    ) -> Dict[str, Any]:
        """Format document data for API output."""
        output = {
            "document_id": document_data.get("document_id"),
            "workspace_id": document_data.get("workspace_id"),
            "project_id": document_data.get("project_id"),
            "title": document_data.get("title"),
            "author_id": document_data.get("author_id"),
            "created_at": document_data.get("created_at"),
            "updated_at": document_data.get("updated_at"),
            "status": document_data.get("status"),
            "version": document_data.get("version"),
            "tags": document_data.get("tags", []),
            "metadata": document_data.get("metadata", {}),
        }

        if include_history and "version_history" in document_data:
            output["version_history"] = document_data.get("version_history", [])

        return output

    async def _generate_summary(self, content: str) -> str:
        """Generate summary of document content."""
        # Simulate AI summary generation
        if len(content) > 500:
            return content[:500] + "..."
        return content

    async def _analyze_sentiment(self, content: str) -> Dict[str, Any]:
        """Analyze sentiment of document content."""
        # Simulate sentiment analysis
        words = content.lower().split()
        positive_words = ["good", "great", "excellent", "positive"]
        negative_words = ["bad", "poor", "terrible", "negative"]

        pos_count = sum(1 for word in words if word in positive_words)
        neg_count = sum(1 for word in words if word in negative_words)

        sentiment = "neutral"
        if pos_count > neg_count:
            sentiment = "positive"
        elif neg_count > pos_count:
            sentiment = "negative"

        return {
            "sentiment": sentiment,
            "confidence": 0.7,
            "positive_words": pos_count,
            "negative_words": neg_count,
        }

    async def _detect_issues(
        self, content: str, confidence_threshold: float
    ) -> List[Dict[str, Any]]:
        """Detect potential issues in document content."""
        # Simulate issue detection
        issues = []

        # Example issues detection
        if "error" in content.lower():
            issues.append({
                "type": "error_reference",
                "severity": "low",
                "confidence": 0.8,
                "location": "multiple",
                "description": "Reference to errors found in content",
            })

        if len(content) < 100:
            issues.append({
                "type": "short_content",
                "severity": "medium",
                "confidence": 0.9,
                "location": "whole_document",
                "description": "Document content is quite short",
            })

        return issues

    async def _calculate_quality_score(
        self,
        document: Dict[str, Any],
        analysis: Dict[str, Any],
        confidence_threshold: float,
    ) -> float:
        """Calculate overall quality score for document."""
        # Simple scoring algorithm
        score = 1.0

        # Reduce score for issues
        issues = analysis.get("issues", [])
        for issue in issues:
            if issue["severity"] == "high":
                score -= 0.3
            elif issue["severity"] == "medium":
                score -= 0.1
            elif issue["severity"] == "low":
                score -= 0.05

        # Increase score for positive sentiment
        sentiment = analysis.get("sentiment", {})
        if isinstance(sentiment, dict) and sentiment.get("sentiment") == "positive":
            score += 0.1

        return max(0.0, min(1.0, score))

    async def _validate_review_decision(
        self, decision: Dict[str, Any], document: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Validate a single review decision."""
        section = decision.get("section", "")
        decision_value = decision.get("decision", "")
        comment = decision.get("comment", "")

        if not section:
            return {"valid": False, "error": "Decision section is required"}
        if not decision_value:
            return {"valid": False, "error": "Decision value is required"}

        # Check if section exists in document
        valid_sections = document.get("metadata", {}).get("sections", [])
        if valid_sections and section not in valid_sections:
            return {"valid": False, "error": f"Section '{section}' not found in document"}

        return {
            "valid": True,
            "decision": {
                "section": section,
                "decision": decision_value,
                "comment": comment,
                "timestamp": datetime.utcnow(),
            },
        }

    async def _process_review(
        self,
        document: Dict[str, Any],
        review_type: str,
        reviewer_id: str,
        decisions: List[Dict[str, Any]],
        comments: str,
    ) -> Dict[str, Any]:
        """Process review based on type and decisions."""
        # Determine approval based on decisions
        approved = True
        for decision in decisions:
            if decision.get("decision") == "reject":
                approved = False
                break

        return {
            "approved": approved,
            "review_type": review_type,
            "reviewer_id": reviewer_id,
            "decisions_count": len(decisions),
            "comments": comments,
            "timestamp": datetime.utcnow(),
        }

    async def _update_document_status(
        self,
        document_id: str,
        workspace_id: str,
        new_status: str,
        reviewer_id: str,
        comments: str,
        decisions: List[Dict[str, Any]],
    ) -> None:
        """Update document status after review."""
        update_data = {
            "status": new_status,
            "updated_at": datetime.utcnow(),
            "reviewer_id": reviewer_id,
            "review_comments": comments,
            "review_decisions": decisions,
        }

        await self.db.update_document(document_id, update_data)

    def _extract_metadata(self, content: str) -> Dict[str, Any]:
        """Extract metadata from document content."""
        # Simple metadata extraction
        metadata = {"word_count": len(content.split())}

        # Try to extract title
        lines = content.strip().split("\n")
        if lines:
            metadata["title"] = lines[0].strip()

        # Try to extract date (simple pattern)
        import re
        date_match = re.search(r"\d{4}-\d{2}-\d{2}", content)
        if date_match:
            metadata["created_date"] = date_match.group(0)

        return metadata

    async def _apply_template(
        self, template_id: str, title: str, content: str
    ) -> Dict[str, Any]:
        """Apply template to document."""
        # Simulate template application
        return {"success": True, "content": f"Template applied to: {title}\n\n{content}"}

    async def run_all_workflows(self) -> Dict[str, Any]:
        """Run all document review workflows and return results."""
        workflows = {
            "document_retrieval": {"status": "pending", "result": None},
            "document_analysis": {"status": "pending", "result": None},
            "document_review": {"status": "pending", "result": None},
            "document_creation": {"status": "pending", "result": None},
        }

        # Example data for demonstration
        example_data = {
            "document_retrieval": {"document_id": "doc_001", "workspace_id": "ws_001"},
            "document_analysis": {"document_id": "doc_001", "workspace_id": "ws_001", "user_id": "user_001"},
            "document_review": {"document_id": "doc_001", "workspace_id": "ws_001", "user_id": "user_002", "review_type": "compliance"},
            "document_creation": {"workspace_id": "ws_001", "user_id": "user_001", "title": "New Document"},
        }

        # Run retrieval
        try:
            result = await self.retrieve_document(**example_data["document_retrieval"])
            workflows["document_retrieval"]["status"] = "completed"
            workflows["document_retrieval"]["result"] = result
        except Exception as e:
            workflows["document_retrieval"]["status"] = "error"
            workflows["document_retrieval"]["result"] = {"error": str(e)}

        # Run analysis
        try:
            result = await self.analyze_document(**example_data["document_analysis"])
            workflows["document_analysis"]["status"] = "completed"
            workflows["document_analysis"]["result"] = result
        except Exception as e:
            workflows["document_analysis"]["status"] = "error"
            workflows["document_analysis"]["result"] = {"error": str(e)}

        # Run review
        try:
            result = await self.review_document(**example_data["document_review"])
            workflows["document_review"]["status"] = "completed"
            workflows["document_review"]["result"] = result
        except Exception as e:
            workflows["document_review"]["status"] = "error"
            workflows["document_review"]["result"] = {"error": str(e)}

        # Run creation
        try:
            result = await self.create_document(**example_data["document_creation"])
            workflows["document_creation"]["status"] = "completed"
            workflows["document_creation"]["result"] = result
        except Exception as e:
            workflows["document_creation"]["status"] = "error"
            workflows["document_creation"]["result"] = {"error": str(e)}

        return workflows


# For backward compatibility, also provide a simple interface
class DocumentReviewToolSimple:
    """Simple interface for document review."""

    def __init__(self):
        self.tool = DocumentReviewTool()

    async def review(
        self,
        document_id: str,
        workspace_id: str,
        user_id: str,
        review_type: str = ReviewType.COMPLIANCE.value,
    ) -> Dict[str, Any]:
        """Simple review method."""
        return await self.tool.review_document(
            document_id=document_id,
            workspace_id=workspace_id,
            user_id=user_id,
            review_type=review_type,
        )

    async def create(
        self,
        workspace_id: str,
        user_id: str,
        title: str,
        content: str = "",
    ) -> Dict[str, Any]:
        """Simple create method."""
        return await self.tool.create_document(
            workspace_id=workspace_id,
            user_id=user_id,
            title=title,
            content=content,
        )

    async def retrieve(
        self,
        document_id: Optional[str] = None,
        workspace_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Simple retrieve method."""
        return await self.tool.retrieve_document(
            document_id=document_id,
            workspace_id=workspace_id,
        )


# Global instances for easy access
review_tool = DocumentReviewTool()
review_tool_simple = DocumentReviewToolSimple()


async def main():
    """Example usage of the document review tool."""
    print("OKTIMAS AI Agent — Document Review Tool")
    print("=" * 60)

    # Initialize tool with mocked dependencies
    tool = DocumentReviewTool(db_manager=None, storage_service=None, ai_service=None)

    print("\n1. Creating a new document...")
    create_result = await tool.create_document(
        workspace_id="workspace_001",
        user_id="user_001",
        title="Project Requirements",
        content="This is a sample document for testing the review tool.",
        tags=["requirements", "project"],
    )
    print(f"Document created: {create_result['document']['document_id']}")

    print("\n2. Retrieving the document...")
    doc_id = create_result["document"]["document_id"]
    retrieve_result = await tool.retrieve_document(document_id=doc_id, workspace_id="workspace_001")
    print(f"Retrieved document: {retrieve_result['documents'][0]['title']}")

    print("\n3. Analyzing the document...")
    analysis_result = await tool.analyze_document(
        document_id=doc_id,
        workspace_id="workspace_001",
        user_id="user_001",
        generate_summary=True,
        extract_sentiment=True,
        detect_issues=True,
    )
    print(f"Analysis complete. Quality score: {analysis_result['analysis']['quality_score']}")
    print(f"Summary: {analysis_result['analysis']['summary'][:100]}...")

    print("\n4. Reviewing the document...")
    review_result = await tool.review_document(
        document_id=doc_id,
        workspace_id="workspace_001",
        user_id="user_002",
        review_type=ReviewType.COMPLIANCE.value,
        decisions=[{"section": "content", "decision": "approve", "comment": "Well formatted"}],
        comments="Looks good overall",
    )
    print(f"Review complete. Approved: {review_result['review']['approved']}")

    print("\n5. Running all workflows...")
    workflows_result = await tool.run_all_workflows()
    print("\nWorkflow Results:")
    for workflow_name, workflow_result in workflows_result.items():
        print(f"  {workflow_name}: {workflow_result['status']}")

    print("\nDocument Review Tool demonstration complete!")


if __name__ == "__main__":
    asyncio.run(main())