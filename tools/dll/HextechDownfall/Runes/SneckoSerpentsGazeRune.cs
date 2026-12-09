using HextechRunes;

namespace HextechDownfall;

public sealed class SneckoSerpentsGazeRune : DownfallRuneBase
{
    protected override string CharacterEntry => "SNECKO";
    protected override int[] ActiveTurns => [3];
    protected override int ExtraCards => 1;
}
