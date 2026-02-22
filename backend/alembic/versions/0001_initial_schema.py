"""initial schema

Revision ID: 0001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa

revision = '0001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        'players',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('full_name', sa.String(), nullable=False),
        sa.Column('first_name', sa.String(), nullable=True),
        sa.Column('last_name', sa.String(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
    )

    op.create_table(
        'teams',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('abbreviation', sa.String(length=10), nullable=True),
        sa.Column('full_name', sa.String(), nullable=True),
        sa.Column('city', sa.String(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint('id'),
    )

    op.create_table(
        'player_team_season',
        sa.Column('player_id', sa.Integer(), nullable=False),
        sa.Column('team_id', sa.Integer(), nullable=True),
        sa.Column('season', sa.String(length=10), nullable=False),
        sa.ForeignKeyConstraint(['player_id'], ['players.id'], ),
        sa.ForeignKeyConstraint(['team_id'], ['teams.id'], ),
        sa.PrimaryKeyConstraint('player_id', 'season'),
    )
    # Index: player_team_season(season, team_id)
    op.create_index('ix_pts_season_team', 'player_team_season', ['season', 'team_id'])

    op.create_table(
        'game_logs',
        sa.Column('id', sa.Integer(), nullable=False, autoincrement=True),
        sa.Column('player_id', sa.Integer(), nullable=False),
        sa.Column('game_id', sa.String(length=20), nullable=True),
        sa.Column('season', sa.String(length=10), nullable=True),
        sa.Column('game_date', sa.Date(), nullable=True),
        sa.Column('matchup', sa.String(length=30), nullable=True),
        sa.Column('minutes', sa.Float(), nullable=True),
        sa.Column('pts', sa.Float(), nullable=True),
        sa.Column('ast', sa.Float(), nullable=True),
        sa.Column('reb', sa.Float(), nullable=True),
        sa.Column('stl', sa.Float(), nullable=True),
        sa.Column('blk', sa.Float(), nullable=True),
        sa.Column('tov', sa.Float(), nullable=True),
        sa.Column('fgm', sa.Float(), nullable=True),
        sa.Column('fga', sa.Float(), nullable=True),
        sa.Column('fg3m', sa.Float(), nullable=True),
        sa.Column('fg3a', sa.Float(), nullable=True),
        sa.Column('ftm', sa.Float(), nullable=True),
        sa.Column('fta', sa.Float(), nullable=True),
        sa.Column('plus_minus', sa.Float(), nullable=True),
        sa.ForeignKeyConstraint(['player_id'], ['players.id'], ),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('player_id', 'game_id', name='uq_gamelog_player_game'),
    )
    # Indexes: game_logs(player_id, season) and game_logs(season)
    op.create_index('ix_gamelogs_player_season', 'game_logs', ['player_id', 'season'])
    op.create_index('ix_gamelogs_season', 'game_logs', ['season'])

    op.create_table(
        'shots',
        sa.Column('id', sa.Integer(), nullable=False, autoincrement=True),
        sa.Column('player_id', sa.Integer(), nullable=False),
        sa.Column('game_id', sa.String(length=20), nullable=True),
        sa.Column('season', sa.String(length=10), nullable=True),
        sa.Column('period', sa.Integer(), nullable=True),
        sa.Column('minutes_remaining', sa.Integer(), nullable=True),
        sa.Column('seconds_remaining', sa.Integer(), nullable=True),
        sa.Column('shot_made_flag', sa.Boolean(), nullable=True),
        sa.Column('shot_type', sa.String(length=30), nullable=True),
        sa.Column('shot_distance', sa.Integer(), nullable=True),
        sa.Column('loc_x', sa.Float(), nullable=True),
        sa.Column('loc_y', sa.Float(), nullable=True),
        sa.Column('action_type', sa.String(length=60), nullable=True),
        sa.Column('shot_zone_basic', sa.String(length=60), nullable=True),
        sa.Column('shot_zone_area', sa.String(length=60), nullable=True),
        sa.Column('shot_zone_range', sa.String(length=60), nullable=True),
        sa.ForeignKeyConstraint(['player_id'], ['players.id'], ),
        sa.PrimaryKeyConstraint('id'),
    )
    # Indexes: shots(player_id, season) and shots(game_id)
    op.create_index('ix_shots_player_season', 'shots', ['player_id', 'season'])
    op.create_index('ix_shots_game_id', 'shots', ['game_id'])


def downgrade() -> None:
    op.drop_index('ix_shots_game_id', table_name='shots')
    op.drop_index('ix_shots_player_season', table_name='shots')
    op.drop_table('shots')
    op.drop_index('ix_gamelogs_season', table_name='game_logs')
    op.drop_index('ix_gamelogs_player_season', table_name='game_logs')
    op.drop_table('game_logs')
    op.drop_index('ix_pts_season_team', table_name='player_team_season')
    op.drop_table('player_team_season')
    op.drop_table('teams')
    op.drop_table('players')
