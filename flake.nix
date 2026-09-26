{
  description = "vogix2 color themes and design system for the Vogix theming system";

  outputs =
    _:
    {
      # Expose the themes directory
      # Structure: {theme}/{night,day}.toml
      themes = ./.;
    };
}
