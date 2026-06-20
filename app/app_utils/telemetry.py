"""Telemetry helpers (minimal stub)."""


def get_tracer():
    """Return a no-op tracer for environments without OpenTelemetry."""
    class DummyTracer:
        def start_as_current_span(self, *args, **kwargs):
            class DummySpan:
                def __enter__(self):
                    return self

                def __exit__(self, *exc):
                    pass

            return DummySpan()

    return DummyTracer()
