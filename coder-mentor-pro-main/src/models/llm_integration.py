"""LLM Integration using google.generativeai GenerativeModel interface.

This module implements a simple wrapper around Google Generative AI using
the `GenerativeModel.generate_content` pattern (matching the user's
`test_genai.py` example). It reads configuration from environment
variables (optionally via python-dotenv), configures the SDK, and
exposes `get_code_review(code, filename)` which returns a dict with
either `review_text` or an `error` + `fallback_review`.

Auth options:
- Set `GOOGLE_API_KEY` in the environment (recommended for quick tests)
- Or set `GOOGLE_APPLICATION_CREDENTIALS` to a service account JSON for ADC

Requires: google-generative-ai or google-cloud-generative-ai package
"""

import os
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

# Load .env if python-dotenv is available
try:
    from dotenv import load_dotenv

    load_dotenv()
except Exception:
    pass

try:
    import google.generativeai as genai
    _HAS_GOOGLE = True
except Exception:
    genai = None
    _HAS_GOOGLE = False


class LLMIntegration:
    def __init__(self) -> None:
        self.client = genai if _HAS_GOOGLE else None
        self.model_name = os.getenv("GOOGLE_GA_MODEL", "chat-bison@001")

        if not _HAS_GOOGLE:
            logger.warning(
                "google.generativeai SDK not installed. Install with: pip install google-generative-ai or google-cloud-generative-ai"
            )
            return

        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            try:
                # configure with API key for simple usage
                genai.configure(api_key=api_key)
                logger.info("Configured google.generativeai with API key")
            except Exception as e:
                logger.error(f"Failed to configure google.generativeai with API key: {e}")
                self.client = None
        else:
            # rely on Application Default Credentials (ADC) if provided
            if os.getenv("GOOGLE_APPLICATION_CREDENTIALS"):
                self.client = genai
                logger.info("Using GOOGLE_APPLICATION_CREDENTIALS for authentication")
            else:
                logger.warning(
                    "No Google credentials found. Set GOOGLE_API_KEY or GOOGLE_APPLICATION_CREDENTIALS"
                )

    def get_code_review(self, code_content: str, filename: str) -> Dict[str, Any]:
        """Generate a code review for the given code and filename.

        Returns:
            dict: { 'review_text': str, ... } on success or
                  { 'error': str, 'fallback_review': {...} } on failure
        """
        if not self.client:
            return {
                "error": "Google Generative AI client not configured",
                "suggestion": "Set GOOGLE_API_KEY or GOOGLE_APPLICATION_CREDENTIALS",
            }

        language = self.detect_language(filename)
        prompt = self.create_review_prompt(code_content, language, filename)

        try:
            model = genai.GenerativeModel(self.model_name)

            # The SDK may accept different params; the simple case is to pass the prompt
            response = model.generate_content(prompt)

            # Extract text from common response shapes
            text: Optional[str] = None
            if hasattr(response, "text") and getattr(response, "text"):
                text = response.text
            elif hasattr(response, "candidates") and len(response.candidates) > 0:
                candidate = response.candidates[0]
                text = getattr(candidate, "content", None) or getattr(candidate, "text", None)
            elif hasattr(response, "output") and isinstance(response.output, list) and len(response.output) > 0:
                first = response.output[0]
                text = getattr(first, "content", None) or getattr(first, "text", None) or str(first)
            else:
                text = str(response)

            return {
                "review_text": text,
                "language": language,
                "model_used": self.model_name,
                "suggestions": self.extract_suggestions(text),
                "severity_levels": self.assess_severity(text),
            }

        except Exception as e:
            logger.exception("Error calling GenerativeModel.generate_content")
            return {
                "error": f"Failed to generate review: {e}",
                "fallback_review": self.generate_fallback_review(code_content, filename),
            }

    def detect_language(self, filename: str) -> str:
        extension_map = {
            ".py": "Python",
            ".js": "JavaScript",
            ".java": "Java",
            ".cpp": "C++",
            ".c": "C",
            ".cs": "C#",
            ".php": "PHP",
            ".rb": "Ruby",
            ".go": "Go",
            ".rs": "Rust",
            ".swift": "Swift",
            ".kt": "Kotlin",
            ".scala": "Scala",
            ".ts": "TypeScript",
        }
        extension = "." + filename.rsplit(".", 1)[1].lower() if "." in filename else ""
        return extension_map.get(extension, "Unknown")

    def create_review_prompt(self, code_content: str, language: str, filename: str) -> str:
        return f"""
Please review the following {language} code from file '{filename}':

```{language.lower()}
{code_content}
```

Analyze for structure, correctness, performance, security, and best practices.
Provide concrete suggestions and, where useful, line references.
"""

    def extract_suggestions(self, review_text: Optional[str]) -> List[str]:
        suggestions: List[str] = []
        if not review_text:
            return suggestions
        for line in review_text.split("\n"):
            if any(k in line.lower() for k in ["suggest", "recommend", "should", "consider", "fix", "avoid"]):
                suggestions.append(line.strip())
        return suggestions[:10]

    def assess_severity(self, review_text: Optional[str]) -> Dict[str, int]:
        if not review_text:
            return {"high": 0, "medium": 0, "low": 0}
        review_lower = review_text.lower()
        high_keywords = ["critical", "severe", "security", "vulnerability", "bug", "exception"]
        medium_keywords = ["improvement", "optimize", "refactor", "enhance", "performance"]
        low_keywords = ["minor", "style", "format", "formatting", "comment"]
        return {
            "high": sum(1 for k in high_keywords if k in review_lower),
            "medium": sum(1 for k in medium_keywords if k in review_lower),
            "low": sum(1 for k in low_keywords if k in review_lower),
        }

    def generate_fallback_review(self, code_content: str, filename: str) -> Dict[str, Any]:
        lines = code_content.splitlines()
        basic_feedback: List[str] = []
        if len(lines) > 100:
            basic_feedback.append("File is large (>100 lines). Consider splitting into smaller modules.")
        long_lines = [i + 1 for i, line in enumerate(lines) if len(line) > 120]
        if long_lines:
            basic_feedback.append(f"Long lines detected at: {long_lines[:5]}")
        if "# TODO" in code_content or "// TODO" in code_content:
            basic_feedback.append("TODO comments found - consider addressing them before review.")
        if not basic_feedback:
            basic_feedback.append("No obvious issues detected by basic static heuristics.")
        return {
            "review_text": "\n".join(basic_feedback),
            "type": "fallback_review",
            "note": "Basic heuristic analysis performed; LLM review unavailable.",
        }

# api_key = os.getenv("GOOGLE_API_KEY")
"""LLM Integration using google.generativeai GenerativeModel interface.

This implementation follows the `test_genai.py` example: it loads
environment variables (via dotenv if present), configures the SDK with
`GOOGLE_API_KEY` (or relies on ADC), reads `GOOGLE_GA_MODEL` from env,
and uses `genai.GenerativeModel(model_name).generate_content(prompt)` to
produce text responses.
"""

import os
import logging
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    # dotenv is optional; behavior falls back to environment variables
    pass

try:
    import google.generativeai as genai
    _HAS_GOOGLE = True
except Exception:
    genai = None
    _HAS_GOOGLE = False


class LLMIntegration:
    def __init__(self):
        self.client = genai if _HAS_GOOGLE else None
        self.model_name = os.getenv('GOOGLE_GA_MODEL', 'chat-bison@001')

        if not _HAS_GOOGLE:
            logger.warning('google.generativeai SDK not installed. Install with: pip install google-generative-ai')
            return

        api_key = os.getenv('GOOGLE_API_KEY')
        if api_key:
            try:
                genai.configure(api_key=api_key)
                logger.info('Configured google.generativeai with API key')
            except Exception as e:
                logger.error(f'Failed to configure google.generativeai with API key: {e}')
                self.client = None
        else:
            # Rely on ADC if present (GOOGLE_APPLICATION_CREDENTIALS)
            if os.getenv('GOOGLE_APPLICATION_CREDENTIALS'):
                self.client = genai
                logger.info('Using GOOGLE_APPLICATION_CREDENTIALS for authentication')
            else:
                logger.warning('No Google credentials found. Set GOOGLE_API_KEY or GOOGLE_APPLICATION_CREDENTIALS')

    def get_code_review(self, code_content: str, filename: str) -> Dict[str, Any]:
        """Generate a code review using GenerativeModel.generate_content.

        Returns a dict containing either 'review_text' or an 'error' key.
        """
        if not self.client:
            return {
                'error': 'Google Generative AI client not configured',
                'suggestion': 'Set GOOGLE_API_KEY or GOOGLE_APPLICATION_CREDENTIALS'
            }

        language = self.detect_language(filename)
        prompt = self.create_review_prompt(code_content, language, filename)

        try:
            # Use the GenerativeModel interface per your example
            model = genai.GenerativeModel(self.model_name)

            # generate_content may accept different shapes; here we pass a simple prompt
            response = model.generate_content(prompt)

            # Try to extract textual content; SDKs expose different attributes
            text: Optional[str] = None
            if hasattr(response, 'text') and getattr(response, 'text'):
                text = response.text
            elif hasattr(response, 'candidates') and len(response.candidates) > 0:
                text = getattr(response.candidates[0], 'content', None) or getattr(response.candidates[0], 'text', None)
            elif hasattr(response, 'output') and isinstance(response.output, list) and len(response.output) > 0:
                first = response.output[0]
                text = getattr(first, 'content', None) or getattr(first, 'text', None) or str(first)
            else:
                text = str(response)

            return {
                'review_text': text,
                'language': language,
                'model_used': self.model_name,
                'suggestions': self.extract_suggestions(text),
                'severity_levels': self.assess_severity(text)
            }

        except Exception as e:
            logger.error(f'Error calling GenerativeModel.generate_content: {e}')
            return {
                'error': f'Failed to generate review: {str(e)}',
                'fallback_review': self.generate_fallback_review(code_content, filename)
            }

    def detect_language(self, filename: str) -> str:
        extension_map = {
            '.py': 'Python',
            '.js': 'JavaScript',
            '.java': 'Java',
            '.cpp': 'C++',
            '.c': 'C',
            '.cs': 'C#',
            '.php': 'PHP',
            '.rb': 'Ruby',
            '.go': 'Go',
            '.rs': 'Rust',
            '.swift': 'Swift',
            '.kt': 'Kotlin',
            '.scala': 'Scala',
            '.ts': 'TypeScript'
        }
        extension = '.' + filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
        return extension_map.get(extension, 'Unknown')

    def create_review_prompt(self, code_content: str, language: str, filename: str) -> str:
        return f"""
Please review the following {language} code from file '{filename}':

```{language.lower()}
{code_content}
```

Analyze for structure, correctness, performance, security, and best practices.
Provide concrete suggestions and, where useful, line references.
"""

    def extract_suggestions(self, review_text: Optional[str]) -> List[str]:
        suggestions: List[str] = []
        if not review_text:
            return suggestions
        for line in review_text.split('\n'):
            if any(k in line.lower() for k in ['suggest', 'recommend', 'should', 'consider', 'fix', 'avoid']):
                suggestions.append(line.strip())
        return suggestions[:10]

    def assess_severity(self, review_text: Optional[str]) -> Dict[str, int]:
        if not review_text:
            return {'high': 0, 'medium': 0, 'low': 0}
        review_lower = review_text.lower()
        high_keywords = ['critical', 'severe', 'security', 'vulnerability', 'bug', 'exception']
        medium_keywords = ['improvement', 'optimize', 'refactor', 'enhance', 'performance']
        low_keywords = ['minor', 'style', 'format', 'formatting', 'comment']
        return {
            'high': sum(1 for k in high_keywords if k in review_lower),
            'medium': sum(1 for k in medium_keywords if k in review_lower),
            'low': sum(1 for k in low_keywords if k in review_lower)
        }

    def generate_fallback_review(self, code_content: str, filename: str) -> Dict[str, Any]:
        lines = code_content.splitlines()
        basic_feedback: List[str] = []
        if len(lines) > 100:
            basic_feedback.append('File is large (>100 lines). Consider splitting into smaller modules.')
        long_lines = [i + 1 for i, line in enumerate(lines) if len(line) > 120]
        if long_lines:
            basic_feedback.append(f'Long lines detected at: {long_lines[:5]}')
        if '# TODO' in code_content or '// TODO' in code_content:
            basic_feedback.append('TODO comments found - consider addressing them before review.')
        if not basic_feedback:
            basic_feedback.append('No obvious issues detected by basic static heuristics.')
        return {
            'review_text': '\n'.join(basic_feedback),
            'type': 'fallback_review',
            'note': 'Basic heuristic analysis performed; LLM review unavailable.'
        }
    
