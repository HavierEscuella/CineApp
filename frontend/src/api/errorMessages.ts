/** Translates backend error texts (English, part of the API contract) into Ukrainian for the UI. */

const ENTITY_NAMES: Record<string, string> = {
  Title: "Фільм або серіал",
  Genre: "Жанр",
  Season: "Сезон",
  Episode: "Серію",
  Playback: "Сеанс перегляду",
  "Playable item": "Відео",
  Notification: "Сповіщення",
  User: "Користувача",
};

type Rule = [RegExp, (...groups: string[]) => string];

const DETAIL_RULES: Rule[] = [
  [/^Invalid email or password$/, () => "Невірний email або пароль"],
  [/^Email (.+) is already registered$/, (email) => `Email ${email} уже зареєстровано`],
  [/^Not authenticated$|^Invalid or expired token$/, () => "Сесія завершилась, увійдіть знову"],
  [/^User no longer exists$/, () => "Користувача більше не існує"],
  [/^Admin role required$/, () => "Потрібні права адміністратора"],
  [/^(.+) (\S+) not found$/, (entity) => `${ENTITY_NAMES[entity] ?? entity} не знайдено`],
  [/^«(.+)» is available with a Premium subscription$/, (t) => `«${t}» доступний з Преміум`],
  [/^Payment failed: card declined$/, () => "Оплату відхилено банком. Перевірте картку"],
  [/^Payment failed: (.+)$/, (reason) => `Оплата не пройшла: ${reason}`],
  [/^You already have an active Premium subscription$/, () => "Преміум уже активний"],
  [/^You have no active Premium subscription$/, () => "У вас немає активної підписки"],
  [/^Genre «(.+)» already exists$/, (name) => `Жанр «${name}» уже існує`],
  [/^Season (\d+) already exists$/, (n) => `Сезон ${n} уже існує`],
  [/^Episode (\d+) already exists$/, (n) => `Серія ${n} уже існує`],
  [/^Only a series has seasons$/, () => "Сезони є лише в серіалів"],
  [/^The kind of a title cannot be changed$/, () => "Тип (фільм чи серіал) змінити не можна"],
  [/^Some (favourite )?genres do not exist$/, () => "Деяких жанрів не існує"],
  [
    /^An admin cannot remove the ADMIN role from themselves$/,
    () => "Не можна зняти роль адміністратора із себе",
  ],
  [/^Period must not be longer than 1 year$/, () => "Період не може перевищувати 1 рік"],
  [/^'from' must not be later than 'to'$/, () => "Дата «з» не може бути пізніше дати «по»"],
  [/^year_from must not be greater than year_to$/, () => "Рік «від» більший за рік «до»"],
  [/^Year must be between (\d+) and (\d+)$/, (a, b) => `Рік має бути від ${a} до ${b}`],
  [/^min_rating must be between .+$/, () => "Рейтинг має бути від 0 до 10"],
  [/^birth date is not realistic$/, () => "Нереальна дата народження"],
  [/^a film needs duration_min and video_url$/, () => "Для фільму вкажіть тривалість і відео"],
  [
    /^a series keeps duration and video in its episodes$/,
    () => "Тривалість і відео серіалу задаються в серіях",
  ],
];

/** Pydantic messages (`msg` of a 422 issue). */
const VALIDATION_RULES: Rule[] = [
  [/^Field required$/, () => "обов'язкове поле"],
  [/^value is not a valid email address/, () => "некоректна адреса email"],
  [/^String should have at least (\d+) characters?$/, (n) => `щонайменше ${n} символ(ів)`],
  [/^String should have at most (\d+) characters?$/, (n) => `не більше ${n} символів`],
  [/^Input should be greater than or equal to (\S+)$/, (n) => `має бути не менше ${n}`],
  [/^Input should be greater than (\S+)$/, (n) => `має бути більше ${n}`],
  [/^Input should be less than or equal to (\S+)$/, (n) => `має бути не більше ${n}`],
  [/^Input should be less than (\S+)$/, (n) => `має бути менше ${n}`],
  [/^Input should be a valid (number|integer)/, () => "має бути числом"],
  [/^Input should be a valid date/, () => "некоректна дата"],
  [/^Value error, (.+)$/, (message) => translateDetail(message)],
];

const FIELD_NAMES: Record<string, string> = {
  email: "Email",
  password: "Пароль",
  display_name: "Ім'я",
  birth_date: "Дата народження",
  name: "Назва",
  title: "Назва",
  description: "Опис",
  year: "Рік",
  country: "Країна",
  rating: "Рейтинг",
  score: "Оцінка",
  number: "Номер",
  duration_min: "Тривалість",
  video_url: "Відео",
  poster_url: "Постер",
  card_token: "Картка",
};

function applyRules(rules: Rule[], message: string): string | null {
  for (const [pattern, render] of rules) {
    const match = pattern.exec(message);
    if (match) return render(...match.slice(1).map((group) => group ?? ""));
  }
  return null;
}

export function translateDetail(message: string): string {
  return applyRules(DETAIL_RULES, message) ?? message;
}

export function translateIssue(loc: (string | number)[], message: string): string {
  const text = applyRules(VALIDATION_RULES, message) ?? message;
  const field = [...loc].reverse().find((part): part is string => typeof part === "string");
  if (!field || field === "body") return text;
  return `${FIELD_NAMES[field] ?? field}: ${text}`;
}
