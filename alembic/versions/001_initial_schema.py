"""Initial schema

Revision ID: 001
Revises: 
Create Date: 2024-01-15 10:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create pr_reviews table
    op.create_table(
        'pr_reviews',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('pr_id', sa.String(), nullable=False),
        sa.Column('repo_id', sa.String(), nullable=False),
        sa.Column('base_sha', sa.String(), nullable=False),
        sa.Column('head_sha', sa.String(), nullable=False),
        sa.Column('author', sa.String(), nullable=False),
        sa.Column('files_changed', postgresql.JSON, nullable=False),
        sa.Column('diff', sa.String()),
        sa.Column('status', sa.Enum('PENDING', 'PROCESSING', 'COMPLETED', 'FAILED', name='reviewstatus'), nullable=False, server_default='PENDING'),
        sa.Column('pr_metadata', postgresql.JSON, default=dict),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), onupdate=sa.func.now(), nullable=False),
    )
    op.create_index('ix_pr_reviews_pr_id', 'pr_reviews', ['pr_id'])
    op.create_index('ix_pr_reviews_repo_id', 'pr_reviews', ['repo_id'])
    
    # Create analysis_reports table
    op.create_table(
        'analysis_reports',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('pr_review_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('pr_reviews.id'), nullable=False),
        sa.Column('file_path', sa.String(), nullable=False),
        sa.Column('language', sa.String(), nullable=False),
        sa.Column('findings', postgresql.JSON, default=list),
        sa.Column('metrics', postgresql.JSON, default=dict),
        sa.Column('summary', sa.Text()),
        sa.Column('generated_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_analysis_reports_pr_review_id', 'analysis_reports', ['pr_review_id'])
    op.create_index('ix_analysis_reports_file_path', 'analysis_reports', ['file_path'])
    
    # Create findings table
    op.create_table(
        'findings',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('analysis_report_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('analysis_reports.id'), nullable=False),
        sa.Column('severity', sa.Enum('CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFO', name='severity'), nullable=False),
        sa.Column('category', sa.Enum('SECURITY', 'QUALITY', 'STYLE', 'PERFORMANCE', 'DOCUMENTATION', 'BUG', name='category'), nullable=False),
        sa.Column('rule', sa.String(), nullable=False),
        sa.Column('message', sa.Text(), nullable=False),
        sa.Column('file_path', sa.String(), nullable=False),
        sa.Column('line', sa.Integer(), nullable=False),
        sa.Column('column', sa.Integer()),
        sa.Column('fix_suggestion', sa.Text()),
        sa.Column('tool', sa.String(), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_findings_analysis_report_id', 'findings', ['analysis_report_id'])
    op.create_index('ix_findings_severity', 'findings', ['severity'])
    op.create_index('ix_findings_file_path', 'findings', ['file_path'])
    
    # Create review_comments table
    op.create_table(
        'review_comments',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('pr_review_id', postgresql.UUID(as_uuid=True), sa.ForeignKey('pr_reviews.id'), nullable=False),
        sa.Column('file_path', sa.String(), nullable=False),
        sa.Column('line', sa.Integer(), nullable=False),
        sa.Column('side', sa.Enum('LEFT', 'RIGHT', name='commentside'), nullable=False),
        sa.Column('severity', sa.Enum('CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFO', name='severity'), nullable=False),
        sa.Column('category', sa.Enum('SECURITY', 'QUALITY', 'STYLE', 'PERFORMANCE', 'DOCUMENTATION', 'BUG', name='category'), nullable=False),
        sa.Column('body', sa.Text(), nullable=False),
        sa.Column('suggestion', sa.Text()),
        sa.Column('posted', sa.Boolean(), default=False, nullable=False),
        sa.Column('posted_at', sa.DateTime(timezone=True)),
        sa.Column('github_comment_id', sa.String()),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index('ix_review_comments_pr_review_id', 'review_comments', ['pr_review_id'])
    op.create_index('ix_review_comments_posted', 'review_comments', ['posted'])
    
    # Create workflow_states table
    op.create_table(
        'workflow_states',
        sa.Column('id', postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column('workflow_id', sa.String(), unique=True, nullable=False),
        sa.Column('pr_review_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('current_agent', sa.String()),
        sa.Column('state_data', postgresql.JSON, default=dict),
        sa.Column('status', sa.Enum('PENDING', 'RUNNING', 'COMPLETED', 'FAILED', name='workflowstatus'), nullable=False, server_default='PENDING'),
        sa.Column('error', sa.Text()),
        sa.Column('started_at', sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column('completed_at', sa.DateTime(timezone=True)),
    )
    op.create_index('ix_workflow_states_workflow_id', 'workflow_states', ['workflow_id'], unique=True)
    op.create_index('ix_workflow_states_pr_review_id', 'workflow_states', ['pr_review_id'])
    op.create_index('ix_workflow_states_status', 'workflow_states', ['status'])


def downgrade() -> None:
    op.drop_table('workflow_states')
    op.drop_table('review_comments')
    op.drop_table('findings')
    op.drop_table('analysis_reports')
    op.drop_table('pr_reviews')
    
    # Drop enums
    sa.Enum(name='workflowstatus').drop(op.get_bind(), checkfirst=True)
    sa.Enum(name='commentside').drop(op.get_bind(), checkfirst=True)
    sa.Enum(name='category').drop(op.get_bind(), checkfirst=True)
    sa.Enum(name='severity').drop(op.get_bind(), checkfirst=True)
    sa.Enum(name='reviewstatus').drop(op.get_bind(), checkfirst=True)
