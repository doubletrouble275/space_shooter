"""Backward-compatible import path for application commands."""
from application.commands import Command, CommandHistory, FireCommand, MoveCommand

__all__ = ["Command", "CommandHistory", "FireCommand", "MoveCommand"]
