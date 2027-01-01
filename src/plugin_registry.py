#!/usr/bin/env python3
"""
Plugin Registry - Lab 7
Dynamically load refinement plugins at runtime.

Plugin interface:
  class RefinementPlugin:
    def name() -> str: Return plugin name
    def run(connector) -> dict: Execute refinement, return results

Usage:
  registry = PluginRegistry()
  registry.register('keyword_refiner', KeywordRefiner())
  plugin = registry.get('keyword_refiner')
  results = plugin.run(connector)
"""

from typing import Dict, Any, Optional
from abc import ABC, abstractmethod


class RefinementPlugin(ABC):
    """Base class for refinement plugins."""

    @abstractmethod
    def name(self) -> str:
        """Return plugin name."""
        pass

    @abstractmethod
    def run(self, connector) -> Dict[str, Any]:
        """
        Execute refinement strategy.

        Args:
            connector: QuestionBankConnector instance

        Returns:
            {
              'name': plugin name,
              'questions_improved': count,
              'before': {'avg_confidence': 0.41, 'unknowns': 12},
              'after': {'avg_confidence': 0.52, 'unknowns': 8},
              'details': [...]
            }
        """
        pass


class PluginRegistry:
    """Registry for managing refinement plugins."""

    def __init__(self):
        """Initialize plugin registry."""
        self.plugins: Dict[str, RefinementPlugin] = {}

    def register(self, plugin_id: str, plugin: RefinementPlugin) -> None:
        """Register a plugin."""
        self.plugins[plugin_id] = plugin

    def get(self, plugin_id: str) -> Optional[RefinementPlugin]:
        """Get plugin by ID."""
        return self.plugins.get(plugin_id)

    def list_plugins(self) -> Dict[str, str]:
        """List all registered plugins with descriptions."""
        return {
            plugin_id: plugin.name()
            for plugin_id, plugin in self.plugins.items()
        }

    def run_plugins(self, connector, plugin_ids: list) -> list:
        """
        Run plugins in sequence.

        Args:
            connector: QuestionBankConnector
            plugin_ids: List of plugin IDs to run

        Returns:
            List of results from each plugin
        """
        results = []

        for plugin_id in plugin_ids:
            plugin = self.get(plugin_id)
            if not plugin:
                print(f"[WARNING] Plugin not found: {plugin_id}")
                continue

            result = plugin.run(connector)
            results.append(result)

        return results

    def get_default_plugins(self) -> list:
        """Get list of default plugins to run."""
        return list(self.plugins.keys())


def create_default_registry():
    """Create registry with built-in plugins."""
    from refinement_plugins import KeywordRefiner, ConfidenceBooster, SubjectDetector

    registry = PluginRegistry()
    registry.register('keyword_refiner', KeywordRefiner())
    registry.register('confidence_booster', ConfidenceBooster())
    registry.register('subject_detector', SubjectDetector())

    return registry


if __name__ == '__main__':
    # Demo
    registry = create_default_registry()

    print("Available Plugins:")
    for plugin_id, name in registry.list_plugins().items():
        print(f"  - {plugin_id}: {name}")
