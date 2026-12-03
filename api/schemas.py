from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field, field_validator


class UsuarioSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_usuario: int
    ra: str
    nome: str
    email: str


class SessaoSaida(BaseModel):
    """Resposta de GET /me: diz se o aluno já concluiu o cadastro (RA)."""

    cadastrado: bool
    email: str
    nome: str
    usuario: UsuarioSaida | None = None


class CadastroEntrada(BaseModel):
    ra: str = Field(min_length=3, max_length=20, pattern=r"^[A-Za-z0-9.\-]+$")
    nome: str | None = Field(default=None, min_length=3, max_length=100)

    @field_validator("ra", "nome", mode="before")
    @classmethod
    def remover_espacos(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor


class DocumentoSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_documento: int
    nome_arquivo: str
    data_upload: datetime | None = None


class ConversaSaida(BaseModel):
    id_conversa: int
    titulo: str
    data_criacao: datetime | None = None
    data_atualizacao: datetime | None = None
    documentos: list[DocumentoSaida] = []


class MensagemSaida(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id_mensagem: int
    origem: str
    conteudo: str
    data_envio: datetime | None = None


class PerguntaEntrada(BaseModel):
    pergunta: str = Field(min_length=1, max_length=2000)

    @field_validator("pergunta", mode="before")
    @classmethod
    def remover_espacos(cls, valor):
        return valor.strip() if isinstance(valor, str) else valor


class FonteSaida(BaseModel):
    id_documento: int
    documento: str
    pagina: int
    similaridade: float


class RespostaSaida(BaseModel):
    pergunta: MensagemSaida
    resposta: MensagemSaida
    fontes: list[FonteSaida]
