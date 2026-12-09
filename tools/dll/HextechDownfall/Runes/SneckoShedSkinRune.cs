using HextechRunes;

namespace HextechDownfall;

public sealed class SneckoShedSkinRune : DownfallRuneBase
{
    protected override string CharacterEntry => "SNECKO";
    protected override int[] ActiveTurns => [1];
    protected override int ExtraCards => 2;
}
