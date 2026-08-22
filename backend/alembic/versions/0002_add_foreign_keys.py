"""add database foreign keys for ownership and cascading cleanup"""

from typing import Sequence, Union

from alembic import op


revision: str = "0002"
down_revision: Union[str, None] = "0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_foreign_key(
        "fk_conversation_user_id_user",
        "conversation",
        "user",
        ["user_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_message_conversation_id_conversation",
        "message",
        "conversation",
        ["conversation_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_knowledge_file_user_id_user",
        "knowledge_file",
        "user",
        ["user_id"],
        ["id"],
        ondelete="CASCADE",
    )
    op.create_foreign_key(
        "fk_document_chunk_file_id_knowledge_file",
        "document_chunk",
        "knowledge_file",
        ["file_id"],
        ["id"],
        ondelete="CASCADE",
    )


def downgrade() -> None:
    op.drop_constraint("fk_document_chunk_file_id_knowledge_file", "document_chunk", type_="foreignkey")
    op.drop_constraint("fk_knowledge_file_user_id_user", "knowledge_file", type_="foreignkey")
    op.drop_constraint("fk_message_conversation_id_conversation", "message", type_="foreignkey")
    op.drop_constraint("fk_conversation_user_id_user", "conversation", type_="foreignkey")
