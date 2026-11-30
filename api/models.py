
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from pgvector.sqlalchemy import Vector

from api.database import Base


class Usuario(Base):
    __tablename__ = "usuario"

    id_usuario = Column(Integer, primary_key=True)
    ra = Column(String(20), unique=True, nullable=False)
    nome = Column(String(100), nullable=False)
    email = Column(String(150), unique=True, nullable=False)
    senha_hash = Column(String(255), nullable=False)
    data_cadastro = Column(DateTime, server_default=func.now())


class Documento(Base):
    __tablename__ = "documento"

    id_documento = Column(Integer, primary_key=True)
    id_usuario = Column(
        Integer,
        ForeignKey("usuario.id_usuario"),
        nullable=False
    )
    nome_arquivo = Column(String(255), nullable=False)
    caminho_arquivo = Column(String(500), nullable=False)
    data_upload = Column(DateTime, server_default=func.now())


class Conversa(Base):
    __tablename__ = "conversa"

    id_conversa = Column(Integer, primary_key=True)
    id_usuario = Column(
        Integer,
        ForeignKey("usuario.id_usuario"),
        nullable=False
    )
    titulo = Column(String(150), nullable=False)
    data_criacao = Column(DateTime, server_default=func.now())
    data_atualizacao = Column(DateTime, server_default=func.now())


class Mensagem(Base):
    __tablename__ = "mensagem"

    id_mensagem = Column(Integer, primary_key=True)
    id_conversa = Column(
        Integer,
        ForeignKey("conversa.id_conversa"),
        nullable=False
    )
    origem = Column(String(20), nullable=False)
    conteudo = Column(Text, nullable=False)
    data_envio = Column(DateTime, server_default=func.now())


class ConversaDocumento(Base):
    __tablename__ = "conversa_documento"

    id_conversa = Column(
        Integer,
        ForeignKey("conversa.id_conversa"),
        primary_key=True
    )
    id_documento = Column(
        Integer,
        ForeignKey("documento.id_documento"),
        primary_key=True
    )


class DocumentoChunk(Base):
    __tablename__ = "documento_chunk"

    id_chunk = Column(Integer, primary_key=True)
    id_documento = Column(
        Integer,
        ForeignKey("documento.id_documento"),
        nullable=False
    )
    numero_pagina = Column(Integer, nullable=False)
    numero_chunk = Column(Integer, nullable=False)
    conteudo = Column(Text, nullable=False)
    embedding = Column(Vector(768), nullable=False)
    data_criacao = Column(DateTime, server_default=func.now())