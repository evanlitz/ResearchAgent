"""Output utilities for saving research reports in Markdown and JSON formats."""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
from pathlib import Path


class OutputManager:
    """Manages output generation for research reports."""

    def __init__(self, output_dir: str = "research_reports"):
        """Initialize output manager.

        Args:
            output_dir: Directory to save reports (default: research_reports)
        """
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(exist_ok=True)

    def generate_filename(self, topic: str) -> str:
        """Generate a filename from topic and timestamp.

        Args:
            topic: Research topic

        Returns:
            Base filename without extension
        """
        # Create timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        # Clean topic for filename
        clean_topic = "".join(
            c if c.isalnum() or c in (' ', '-', '_') else '_'
            for c in topic
        )
        clean_topic = clean_topic.strip().replace(' ', '_')[:50]

        return f"{timestamp}_{clean_topic}"

    def save_markdown(
        self,
        content: str,
        topic: str,
        metadata: Optional[Dict] = None,
        filename: Optional[str] = None
    ) -> str:
        """Save research report as Markdown file.

        Args:
            content: Main report content
            topic: Research topic
            metadata: Optional metadata to include in frontmatter
            filename: Optional custom filename (without extension)

        Returns:
            Path to saved file
        """
        if not filename:
            filename = self.generate_filename(topic)

        filepath = self.output_dir / f"{filename}.md"

        # Build markdown with frontmatter
        markdown = ""

        if metadata:
            markdown += "---\n"
            markdown += f"topic: {topic}\n"
            markdown += f"generated: {datetime.now().isoformat()}\n"
            for key, value in metadata.items():
                if key not in ['topic', 'generated']:
                    markdown += f"{key}: {value}\n"
            markdown += "---\n\n"

        markdown += f"# {topic}\n\n"
        markdown += content

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(markdown)

        return str(filepath)

    def save_json(
        self,
        data: Dict,
        topic: str,
        filename: Optional[str] = None
    ) -> str:
        """Save research data as JSON file.

        Args:
            data: Research data dictionary
            topic: Research topic
            filename: Optional custom filename (without extension)

        Returns:
            Path to saved file
        """
        if not filename:
            filename = self.generate_filename(topic)

        filepath = self.output_dir / f"{filename}.json"

        # Ensure data has core fields
        output_data = {
            "topic": topic,
            "generated_at": datetime.now().isoformat(),
            **data
        }

        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)

        return str(filepath)

    def save_research_report(
        self,
        topic: str,
        report_content: str,
        search_queries: List[str],
        sources: List[Dict],
        quality_score: Optional[float] = None,
        reviewer_feedback: Optional[str] = None,
        metadata: Optional[Dict] = None
    ) -> Dict[str, str]:
        """Save complete research report in both Markdown and JSON formats.

        Args:
            topic: Research topic
            report_content: Main report text
            search_queries: List of search queries used
            sources: List of source dictionaries (title, url, description)
            quality_score: Optional quality score from reviewer
            reviewer_feedback: Optional feedback from reviewer
            metadata: Optional additional metadata

        Returns:
            Dictionary with 'markdown_path' and 'json_path'
        """
        filename = self.generate_filename(topic)

        # Prepare markdown content
        md_content = report_content + "\n\n"

        # Add sources section
        if sources:
            md_content += "## Sources\n\n"
            for i, source in enumerate(sources, 1):
                md_content += f"{i}. **{source.get('title', 'Untitled')}**\n"
                if 'url' in source:
                    md_content += f"   - URL: {source['url']}\n"
                if 'description' in source:
                    md_content += f"   - {source['description']}\n"
                md_content += "\n"

        # Add review info if available
        if reviewer_feedback:
            md_content += "## Reviewer Feedback\n\n"
            md_content += reviewer_feedback + "\n\n"

        if quality_score is not None:
            md_content += f"**Quality Score**: {quality_score}/10\n\n"

        # Prepare metadata
        md_metadata = {
            "quality_score": quality_score,
            "num_sources": len(sources),
            "num_queries": len(search_queries),
            **(metadata or {})
        }

        # Prepare JSON data
        json_data = {
            "report": report_content,
            "search_queries": search_queries,
            "sources": sources,
            "quality_score": quality_score,
            "reviewer_feedback": reviewer_feedback,
            "metadata": metadata
        }

        # Save both formats
        md_path = self.save_markdown(md_content, topic, md_metadata, filename)
        json_path = self.save_json(json_data, topic, filename)

        return {
            "markdown_path": md_path,
            "json_path": json_path
        }
