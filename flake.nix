{
  description = "Vogix color themes and design system";

  outputs =
    _:
    {
      # Expose the themes directory
      # Structure: {theme}/{night,day}.toml
      themes = ./.;
    };
}
