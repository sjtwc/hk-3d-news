import { useMemo, useState } from "react";
import { useTranslation } from "react-i18next";
import type { District } from "../../lib/api/types";
import { Field } from "../ui";

export function DistrictSearch({
  districts,
  onSelect,
}: {
  districts: District[];
  onSelect: (code: string) => void;
}) {
  const { t } = useTranslation();
  const [value, setValue] = useState("");
  const options = useMemo(
    () =>
      districts.map((district) => ({
        code: district.code,
        label: `${district.name_en} / ${district.name_zh_hant}`,
        haystack: [district.name_en, district.name_zh_hant, ...district.aliases]
          .join(" ")
          .toLowerCase(),
      })),
    [districts],
  );

  const resolve = (text: string) => {
    const needle = text.trim().toLowerCase();
    if (!needle) return;
    const match =
      options.find((option) => option.label.toLowerCase() === needle) ??
      options.find((option) => option.haystack.includes(needle));
    if (match) onSelect(match.code);
  };

  return (
    <Field label={t("searchDistrict")} htmlFor="district-search">
      <input
        id="district-search"
        list="district-options"
        value={value}
        placeholder={t("searchDistrict")}
        onChange={(event) => setValue(event.target.value)}
        onKeyDown={(event) => {
          if (event.key === "Enter") resolve(value);
        }}
        onBlur={() => resolve(value)}
      />
      <datalist id="district-options">
        {options.map((option) => (
          <option key={option.code} value={option.label} />
        ))}
      </datalist>
    </Field>
  );
}
