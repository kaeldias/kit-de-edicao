"""Compatibility entry point for earlier kit versions."""
if __package__:
    from .preparar_midia import main, preparar
else:
    from preparar_midia import main, preparar


if __name__ == "__main__":
    main()
