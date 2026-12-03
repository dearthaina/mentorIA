"""
Autenticação do MentorIA.

O login é feito no frontend com o Google, via Supabase Auth.
O frontend envia o access token do Supabase no cabeçalho
    Authorization: Bearer <token>
e aqui o token é validado junto ao próprio Supabase.

Regras:
- Sem token ou token inválido/expirado      -> 401
- E-mail fora do domínio @eniac.edu.br       -> 403
- Login válido, mas sem RA cadastrado        -> 403 (cadastro pendente)
"""

from dataclasses import dataclass
from uuid import UUID

import httpx
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session
from supabase_auth.errors import AuthApiError, AuthError, AuthRetryableError

from api.database import get_db
from api.models import Usuario
from api.supabase_client import supabase

DOMINIO_INSTITUCIONAL = "eniac.edu.br"

CADASTRO_PENDENTE = "cadastro_pendente"

esquema_bearer = HTTPBearer(auto_error=False)


@dataclass
class UsuarioAutenticado:
    """Dados do login vindos do Supabase Auth (ainda sem o RA)."""

    auth_uid: UUID
    email: str
    nome: str


def email_institucional_valido(email: str | None) -> bool:
    if not email:
        return False

    email = email.strip().lower()
    usuario, separador, dominio = email.rpartition("@")

    return bool(usuario) and separador == "@" and dominio == DOMINIO_INSTITUCIONAL


def _nao_autenticado(mensagem: str) -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail=mensagem,
        headers={"WWW-Authenticate": "Bearer"}
    )


def _nome_do_usuario(user) -> str:
    metadados = user.user_metadata or {}

    nome = (
        metadados.get("full_name")
        or metadados.get("name")
        or user.email.split("@")[0]
    )

    return nome.strip()[:100]


def validar_usuario_supabase(user) -> UsuarioAutenticado:
    """
    Aplica as regras do MentorIA ao usuário retornado pelo Supabase.
    Separada da chamada ao Supabase para poder ser testada isoladamente.
    """
    if user is None or not getattr(user, "id", None):
        raise _nao_autenticado("Sessão inválida. Faça login novamente.")

    if not email_institucional_valido(user.email):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Acesso permitido apenas com e-mail institucional @eniac.edu.br."
        )

    return UsuarioAutenticado(
        auth_uid=UUID(str(user.id)),
        email=user.email.strip().lower(),
        nome=_nome_do_usuario(user)
    )


def obter_usuario_autenticado(
    credenciais: HTTPAuthorizationCredentials | None = Depends(esquema_bearer)
) -> UsuarioAutenticado:
    if credenciais is None or credenciais.scheme.lower() != "bearer":
        raise _nao_autenticado("Autenticação necessária.")

    try:
        resposta = supabase.auth.get_user(credenciais.credentials)

    except (AuthRetryableError, httpx.HTTPError) as erro:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Não foi possível validar o login agora. Tente novamente."
        ) from erro

    except (AuthApiError, AuthError) as erro:
        raise _nao_autenticado("Sessão inválida ou expirada. Faça login novamente.") from erro

    return validar_usuario_supabase(resposta.user if resposta else None)


def buscar_usuario_cadastrado(
    db: Session,
    autenticado: UsuarioAutenticado
) -> Usuario | None:
    """
    Procura o aluno pelo id do Supabase Auth. Se não encontrar, procura
    pelo e-mail (usuários criados antes do login Google) e faz o vínculo.
    """
    usuario = db.query(Usuario).filter(
        Usuario.auth_uid == autenticado.auth_uid
    ).first()

    if usuario:
        return usuario

    usuario = db.query(Usuario).filter(
        Usuario.email == autenticado.email
    ).first()

    if usuario is None:
        return None

    if usuario.auth_uid is not None:
        # E-mail já vinculado a outra conta do Supabase Auth
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail="Este e-mail já está vinculado a outra conta."
        )

    usuario.auth_uid = autenticado.auth_uid
    db.commit()
    db.refresh(usuario)

    return usuario


def obter_usuario_atual(
    autenticado: UsuarioAutenticado = Depends(obter_usuario_autenticado),
    db: Session = Depends(get_db)
) -> Usuario:
    usuario = buscar_usuario_cadastrado(db, autenticado)

    if usuario is None:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "codigo": CADASTRO_PENDENTE,
                "mensagem": "Conclua seu cadastro informando o RA."
            }
        )

    return usuario
