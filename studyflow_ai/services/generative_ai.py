from __future__ import annotations

import os

from dotenv import find_dotenv, load_dotenv
from openai import APIConnectionError, APIStatusError, APITimeoutError, OpenAI, OpenAIError

from studyflow_ai.config import GROQ_ENV_KEY, OPENAI_ENV_KEY


class AIConfigurationError(RuntimeError):
    """Raised when the OpenAI API key is not configured."""


class AIRequestError(RuntimeError):
    """Raised when the OpenAI request fails."""


class GenerativeAIService:
    def __init__(self):
        env_path = find_dotenv(usecwd=True)
        load_dotenv(env_path or None)
        self.provider = self._load_provider()
        self.api_key = self._load_api_key()
        self.model = self._load_model()
        self.base_url = self._load_base_url()
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url) if self.api_key else None

    def is_configured(self) -> bool:
        return bool(self.api_key)

    def generate(self, action: str, prompt: str) -> str:
        if not self.is_configured():
            raise AIConfigurationError(
                "A chave da IA não foi configurada. Use OPENAI_API_KEY=sk-... ou GROQ_API_KEY=gsk_... no arquivo .env."
            )
        return self._call_openai(action, prompt)

    def generate_with_instructions(self, instructions: str, prompt: str) -> str:
        if not self.is_configured():
            raise AIConfigurationError(
                "A chave da IA não foi configurada. Use OPENAI_API_KEY=sk-... ou GROQ_API_KEY=gsk_... no arquivo .env."
            )
        if not self.client:
            raise AIConfigurationError(
                "A chave da IA não foi configurada. Use OPENAI_API_KEY=sk-... ou GROQ_API_KEY=gsk_... no arquivo .env."
            )

        try:
            response = self.client.responses.create(
                model=self.model,
                instructions=instructions,
                input=prompt,
                temperature=0.7,
            )
        except APIStatusError as exc:
            raise AIRequestError(self._friendly_http_error(exc)) from exc
        except APIConnectionError as exc:
            raise AIRequestError(f"Não consegui conectar à {self.provider.upper()} agora. Verifique sua internet e tente novamente.") from exc
        except APITimeoutError as exc:
            raise AIRequestError(f"A {self.provider.upper()} demorou para responder. Tente novamente em alguns segundos.") from exc
        except OpenAIError as exc:
            raise AIRequestError(str(exc) or f"A {self.provider.upper()} retornou um erro inesperado.") from exc

        output = response.output_text.strip()
        if not output:
            raise AIRequestError(f"Recebi uma resposta inesperada da {self.provider.upper()}. Tente novamente.")
        return output

    def _load_provider(self) -> str:
        configured = os.getenv("AI_PROVIDER", "").strip().lower()
        if configured in {"openai", "groq"}:
            return configured
        openai_key = self._clean_key(os.getenv(OPENAI_ENV_KEY, ""))
        groq_key = self._clean_key(os.getenv(GROQ_ENV_KEY, ""))
        if groq_key.startswith("gsk"):
            return "groq"
        if openai_key.startswith("gsk"):
            return "groq"
        return "openai"

    def _load_api_key(self) -> str:
        if self.provider == "groq":
            return self._clean_key(os.getenv(GROQ_ENV_KEY, "")) or self._clean_key(os.getenv(OPENAI_ENV_KEY, ""))
        return self._clean_key(os.getenv(OPENAI_ENV_KEY, ""))

    def _load_model(self) -> str:
        if self.provider == "groq":
            return os.getenv("GROQ_MODEL", "openai/gpt-oss-20b").strip() or "openai/gpt-oss-20b"
        return os.getenv("OPENAI_MODEL", "gpt-4o-mini").strip() or "gpt-4o-mini"

    def _load_base_url(self) -> str:
        if self.provider == "groq":
            return os.getenv("GROQ_BASE_URL", "https://api.groq.com/openai/v1").strip().rstrip("/")
        return os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1").strip().rstrip("/")

    def _clean_key(self, raw_key: str) -> str:
        key = raw_key.strip()
        if key.startswith(f"{OPENAI_ENV_KEY}=") or key.startswith(f"{GROQ_ENV_KEY}="):
            key = key.split("=", 1)[1].strip()
        return key.strip("'\"")

    def _call_openai(self, action: str, prompt: str) -> str:
        if not self.client:
            raise AIConfigurationError(
                "A chave da IA não foi configurada. Use OPENAI_API_KEY=sk-... ou GROQ_API_KEY=gsk_... no arquivo .env."
            )

        try:
            response = self.client.responses.create(
                model=self.model,
                instructions=(
                    "Você é o Study, mentor de estudos do StudyFlow AI. "
                    "Responda em português do Brasil, com tom acolhedor, objetivo e prático."
                ),
                input=self._build_prompt(action, prompt),
                temperature=0.7,
            )
        except APIStatusError as exc:
            raise AIRequestError(self._friendly_http_error(exc)) from exc
        except APIConnectionError as exc:
            raise AIRequestError(f"Não consegui conectar à {self.provider.upper()} agora. Verifique sua internet e tente novamente.") from exc
        except APITimeoutError as exc:
            raise AIRequestError(f"A {self.provider.upper()} demorou para responder. Tente novamente em alguns segundos.") from exc
        except OpenAIError as exc:
            raise AIRequestError(str(exc) or f"A {self.provider.upper()} retornou um erro inesperado.") from exc

        output = response.output_text.strip()
        if not output:
            raise AIRequestError(f"Recebi uma resposta inesperada da {self.provider.upper()}. Tente novamente.")
        return output

    def _build_prompt(self, action: str, prompt: str) -> str:
        instructions = {
            "quiz": "Crie um quiz de múltipla escolha com gabarito e explicação curta.",
            "resumo": "Crie um resumo claro, organizado por tópicos.",
            "flashcards": "Crie flashcards no formato Frente / Verso.",
            "plano": "Monte um plano de estudos prático em blocos de tempo.",
            "explicar": "Explique o conteúdo de forma simples, com exemplo e exercício rápido.",
        }
        return f"{instructions.get(action, 'Ajude o aluno com o pedido abaixo.')}\n\nPedido do aluno: {prompt}"

    def _friendly_http_error(self, exc: APIStatusError) -> str:
        details = getattr(exc, "message", "") or str(exc)
        status_code = exc.status_code
        if status_code == 401:
            expected = "gsk" if self.provider == "groq" else "sk-"
            return f"A chave da {self.provider.upper()} parece inválida. Confira se o valor no .env começa com {expected} e não tem espaços."
        if status_code == 403:
            return (
                f"A {self.provider.upper()} recusou o acesso. Confira se a chave pertence à sua conta, "
                "se está ativa e se tem permissão para usar o modelo configurado."
            )
        if status_code == 429:
            return f"A {self.provider.upper()} recusou por limite, créditos ou rate limit. Verifique sua conta ou tente novamente mais tarde."
        if status_code == 404:
            model_env = "GROQ_MODEL" if self.provider == "groq" else "OPENAI_MODEL"
            return f"O modelo configurado ({self.model}) não foi encontrado. Ajuste {model_env} no .env."
        if status_code >= 500:
            return f"A {self.provider.upper()} está instável agora. Tente novamente em alguns instantes."
        return details or f"A {self.provider.upper()} retornou erro HTTP {status_code}."

    def _local_response(self, action: str, prompt: str) -> str:
        if action == "quiz":
            return f"Quiz rápido sobre {prompt}: 1) Defina o tema. 2) Resolva um exemplo. 3) Explique o erro comum."
        if action == "flashcards":
            return f"Flashcards para {prompt}: conceito, exemplo, aplicação e revisão ativa."
        if action == "plano":
            return f"Plano para {prompt}: teoria, exercícios, revisão e quiz em blocos Pomodoro."
        if action == "explicar":
            return f"Explicação simples: {prompt} pode ser estudado em definição, exemplo e prática guiada."
        return f"Resumo de {prompt}: liste ideias principais, palavras-chave e um exemplo final."
