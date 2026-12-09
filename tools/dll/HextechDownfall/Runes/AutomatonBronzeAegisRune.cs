using HextechRunes;

namespace HextechDownfall;

public sealed class AutomatonBronzeAegisRune : DownfallRuneBase
{
    protected override string CharacterEntry => "AUTOMATON";
    protected override int[] ActiveTurns => [1];
    protected override int ExtraCards => 2;
}
