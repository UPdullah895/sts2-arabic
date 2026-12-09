using HextechRunes;

namespace HextechDownfall;

public sealed class AutomatonEncodeSurgeRune : DownfallRuneBase
{
    protected override string CharacterEntry => "AUTOMATON";
    protected override int[] ActiveTurns => [1, 2];
    protected override int ExtraCards => 1;
}
