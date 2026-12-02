import { useTranslation } from "react-i18next";
import { Button } from "../ui";

export function EmptyFilterState({ onReset }: { onReset: () => void }) {
  const { t } = useTranslation();
  return (
    <div className="state" role="status">
      <p>{t("emptyFilters")}</p>
      <p className="muted">{t("filterEmptyHint")}</p>
      <Button variant="primary" onClick={onReset}>
        {t("reset")}
      </Button>
    </div>
  );
}
