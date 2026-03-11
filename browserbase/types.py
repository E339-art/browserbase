"""Type definitions for browserbase."""
from __future__ import annotations

from typing import Any, Dict, List, Literal, Optional, Union

# Selector types
SelectorType = Literal["css", "xpath", "text", "id"]

# Extraction schema value types
ExtractValue = Union[str, List[str], Dict[str, Any]]
ExtractSchema = Dict[str, ExtractValue]

# Cookie type
Cookie = Dict[str, Any]

# Headers type
Headers = Dict[str, str]

# Proxy config
ProxyConfig = Dict[str, Optional[str]]

# Viewport config
ViewportSize = Dict[str, int]

# Wait condition
WaitCondition = Literal["load", "domcontentloaded", "networkidle", "commit"]
