using HextechRunes;

namespace HextechDownfall;

public sealed class AutomatonOverclockRune : DownfallRuneBase
{
    protected override string CharacterEntry => "AUTOMATON";
    protected override int[] ActiveTurns => [1];
    protected override int ExtraCards => 1;
}
