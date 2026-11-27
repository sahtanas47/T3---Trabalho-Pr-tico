from sqlalchemy import Column, Integer, String, ForeignKey, Table
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


emprestimos = Table(
    'emprestimos', Base.metadata,
    Column('usuario_id', Integer, ForeignKey('usuarios.id'), primary_key=True),
    Column('item_id', Integer, ForeignKey('itens.id'), primary_key=True),
)


class Prateleira(Base):
    __tablename__ = 'prateleiras'
    id = Column(Integer, primary_key=True)
    codigo = Column(String, unique=True, nullable=False)
    itens = relationship('Item', back_populates='prateleira')

    def __repr__(self):
        return f"Prateleira({self.id}, {self.codigo!r})"


class Item(Base):
    __tablename__ = 'itens'
    id = Column(Integer, primary_key=True)
    titulo = Column(String, nullable=False)
    ano = Column(Integer)
    autor = Column(String)
    tipo = Column(String)  

    prateleira_id = Column(Integer, ForeignKey('prateleiras.id'))
    prateleira = relationship('Prateleira', back_populates='itens')

   usuarios = relationship('Usuario', secondary=emprestimos, back_populates='itens')

   __mapper_args__ = {'polymorphic_on': tipo, 'polymorphic_identity': 'item'}

    def disponivel(self):
        return len(self.usuarios) == 0

    def emprestar(self, usuario):
        if not self.disponivel():
            return False
        self.usuarios.append(usuario)
        return True

    def devolver(self, usuario):
        if usuario not in self.usuarios:
            return False
        self.usuarios.remove(usuario)
        return True

    def detalhes(self):
        return f"{self.titulo} ({self.ano}) - {self.autor}"

    def __repr__(self):
        return f"{self.__class__.__name__}({self.id}, {self.titulo!r})"


class Livro(Item):
    __tablename__ = 'livros'
    item_id = Column(Integer, ForeignKey('itens.id'), primary_key=True)
    num_paginas = Column(Integer)

    __mapper_args__ = {'polymorphic_identity': 'livro'}

    def detalhes(self):
        return f"{super().detalhes()} - {self.num_paginas} páginas"


class HQ(Item):
    __tablename__ = 'hqs'
    item_id = Column(Integer, ForeignKey('itens.id'), primary_key=True)
    edicao = Column(Integer)

    __mapper_args__ = {'polymorphic_identity': 'hq'}

    def detalhes(self):
        return f"{super().detalhes()} - edição nº {self.edicao}"


class Usuario(Base):
    __tablename__ = 'usuarios'
    id = Column(Integer, primary_key=True)
    nome = Column(String, nullable=False)
    cpf = Column(String, unique=True, nullable=False)

    itens = relationship('Item', secondary=emprestimos, back_populates='usuarios')

    def __repr__(self):
        return f"Usuario({self.id}, {self.nome!r})"
