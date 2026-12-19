from dataclasses import dataclass, field


@dataclass(frozen=True)
class SieveConfig:
    token_budget: int = 1500
    max_array_items: int = 5
    typical_samples: int = 2
    anomaly_samples: int = 2
    drop_nulls: bool = True
    drop_empty_containers: bool = True
    drop_empty_strings: bool = True
    noise_keys: frozenset[str] = field(default_factory=lambda: frozenset({"debug", "trace", "stack_trace"}))

    def __post_init__(self):
        if self.token_budget < 1 or self.max_array_items < 0 or self.typical_samples < 0 or self.anomaly_samples < 0:
            raise ValueError("Budgets and sample counts must be nonnegative; token_budget must be positive")


@dataclass
class PruningReport:
    original_tokens: int = 0
    final_tokens: int = 0
    removed_nulls: int = 0
    removed_empty_strings: int = 0
    removed_empty_containers: int = 0
    removed_noise_keys: int = 0
    removed_leaves: int = 0
    summarized_arrays: int = 0

    @property
    def reduction_ratio(self) -> float:
        return 0.0 if not self.original_tokens else (self.original_tokens - self.final_tokens) / self.original_tokens

    @property
    def reduction_percent(self) -> float:
        return self.reduction_ratio * 100

    def merge(self, other: "PruningReport") -> None:
        for name in self.__dataclass_fields__:
            setattr(self, name, getattr(self, name) + getattr(other, name))
