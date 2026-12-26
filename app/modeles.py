"""Les données. On garde le strict minimum : un prénom, une langue, un programme, des ressentis.
Aucun numéro de téléphone n'est enregistré en clair, seulement une empreinte."""
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


def maintenant():
    return datetime.now(timezone.utc).replace(tzinfo=None)


class Base(DeclarativeBase):
    pass


class Utilisateur(Base):
    __tablename__ = "utilisateur"
    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(200), unique=True)
    mot_de_passe: Mapped[str] = mapped_column(String(300))
    code: Mapped[str | None] = mapped_column(String(300))
    version: Mapped[int] = mapped_column(Integer, default=1)


class Patient(Base):
    __tablename__ = "patient"
    id: Mapped[int] = mapped_column(primary_key=True)
    prenom: Mapped[str] = mapped_column(String(60))
    langue: Mapped[str] = mapped_column(String(2), default="fr")
    ambiance: Mapped[str] = mapped_column(String(1), default="f")
    code: Mapped[str | None] = mapped_column(String(64), unique=True)
    code_fin: Mapped[datetime | None] = mapped_column(DateTime)
    relie_le: Mapped[datetime | None] = mapped_column(DateTime)
    accord_le: Mapped[datetime | None] = mapped_column(DateTime)
    rdv: Mapped[datetime | None] = mapped_column(DateTime, index=True)
    cree_le: Mapped[datetime] = mapped_column(DateTime, default=maintenant)
    rythme: Mapped[str] = mapped_column(String(10), default="tous")
    programme_le: Mapped[datetime | None] = mapped_column(DateTime)
    lignes: Mapped[list["Ligne"]] = relationship(order_by="Ligne.ordre", cascade="all, delete-orphan", back_populates="patient")
    seances: Mapped[list["Seance"]] = relationship(cascade="all, delete-orphan", order_by="Seance.faite_le")
    liens: Mapped[list["Lien"]] = relationship(cascade="all, delete-orphan")
    identites: Mapped[list["Identite"]] = relationship(cascade="all, delete-orphan")


class Exercice(Base):
    __tablename__ = "exercice"
    id: Mapped[int] = mapped_column(primary_key=True)
    cle: Mapped[str | None] = mapped_column(String(120), unique=True)
    zone: Mapped[str] = mapped_column(String(40), index=True)
    nom_fr: Mapped[str] = mapped_column(String(80))
    nom_de: Mapped[str] = mapped_column(String(80))
    consigne_fr: Mapped[str] = mapped_column(Text)
    consigne_de: Mapped[str] = mapped_column(Text)
    mouvement: Mapped[dict] = mapped_column(JSON)
    series: Mapped[int] = mapped_column(Integer, default=3)
    fois: Mapped[int] = mapped_column(Integer, default=10)
    tenu: Mapped[int] = mapped_column(Integer, default=0)
    un_cote: Mapped[bool] = mapped_column(Boolean, default=False)
    elastique: Mapped[bool] = mapped_column(Boolean, default=False)
    charge: Mapped[bool] = mapped_column(Boolean, default=False)
    # brouillon : à relire ; valide : peut être donné ; masque : Amine ne le donne jamais ; retire : pas encore de vidéo
    statut: Mapped[str] = mapped_column(String(10), default="brouillon", index=True)
    souvent: Mapped[bool] = mapped_column(Boolean, default=False)
    valide_le: Mapped[datetime | None] = mapped_column(DateTime)


class Ligne(Base):
    """Un exercice dans le programme d'un patient."""
    __tablename__ = "ligne"
    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patient.id", ondelete="CASCADE"), index=True)
    exercice_id: Mapped[int] = mapped_column(ForeignKey("exercice.id"))
    ordre: Mapped[int] = mapped_column(Integer, default=0)
    series: Mapped[int] = mapped_column(Integer)
    fois: Mapped[int] = mapped_column(Integer)
    cote: Mapped[str] = mapped_column(String(10), default="")
    version: Mapped[str] = mapped_column(String(12), default="")
    patient: Mapped[Patient] = relationship(back_populates="lignes")
    exercice: Mapped[Exercice] = relationship()


class Seance(Base):
    __tablename__ = "seance"
    __table_args__ = (UniqueConstraint("patient_id", "envoi"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patient.id", ondelete="CASCADE"), index=True)
    faite_le: Mapped[datetime] = mapped_column(DateTime, default=maintenant, index=True)
    avis: Mapped[str] = mapped_column(String(10))
    exercice_id: Mapped[int | None] = mapped_column(ForeignKey("exercice.id"))
    envoi: Mapped[str] = mapped_column(String(40))
    exercice: Mapped[Exercice | None] = relationship()


class Lien(Base):
    """Un lien personnel. Seule l'empreinte est gardée : le lien ne peut pas être retrouvé dans la base."""
    __tablename__ = "lien"
    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patient.id", ondelete="CASCADE"), index=True)
    empreinte: Mapped[str] = mapped_column(String(64), unique=True)
    fin: Mapped[datetime] = mapped_column(DateTime)


class Identite(Base):
    """Empreinte d'un numéro WhatsApp ou d'un identifiant WhatsApp sans numéro."""
    __tablename__ = "identite"
    __table_args__ = (UniqueConstraint("patient_id", "empreinte"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    patient_id: Mapped[int] = mapped_column(ForeignKey("patient.id", ondelete="CASCADE"), index=True)
    empreinte: Mapped[str] = mapped_column(String(64), index=True)


class MessageRecu(Base):
    """Identifiants des messages déjà traités, sans leur contenu."""
    __tablename__ = "message_recu"
    id: Mapped[str] = mapped_column(String(64), primary_key=True)
    recu_le: Mapped[datetime] = mapped_column(DateTime, default=maintenant)


class Essai(Base):
    """Compteur pour freiner les essais répétés."""
    __tablename__ = "essai"
    cle: Mapped[str] = mapped_column(String(64), primary_key=True)
    nombre: Mapped[int] = mapped_column(Integer, default=0)
    fin: Mapped[datetime] = mapped_column(DateTime)


class Journal(Base):
    """Qui a fait quoi, et quand. Sans donnée de santé."""
    __tablename__ = "journal"
    id: Mapped[int] = mapped_column(primary_key=True)
    le: Mapped[datetime] = mapped_column(DateTime, default=maintenant)
    action: Mapped[str] = mapped_column(String(120))
    patient_id: Mapped[int | None] = mapped_column(Integer)
