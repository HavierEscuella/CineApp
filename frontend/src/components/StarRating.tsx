import { Icon } from "./Icon";

const SCORES = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10];

interface Props {
  value: number | null;
  onChange: (score: number | null) => void;
  disabled?: boolean;
}

/** Ten clickable stars; clicking the current score clears the rating. */
export function StarRating({ value, onChange, disabled }: Props) {
  return (
    <div className="stars" role="group" aria-label="Ваша оцінка">
      {SCORES.map((score) => (
        <button
          key={score}
          type="button"
          className={`stars__star${value !== null && score <= value ? " stars__star--on" : ""}`}
          aria-label={`Оцінка ${score}`}
          aria-pressed={value === score}
          disabled={disabled}
          onClick={() => onChange(value === score ? null : score)}
        >
          <Icon name="star" size={18} />
        </button>
      ))}
    </div>
  );
}
