import { useState } from "react";

import type { ReportName } from "../../api/admin";
import type { Period } from "../../api/types";
import { PeriodPicker } from "../../components/PeriodPicker";
import { QueryState } from "../../components/QueryState";
import { ReportView } from "../../components/ReportView";
import { PageHeader, Segmented } from "../../components/widgets";
import { useReport } from "../../queries/admin";
import { defaultPeriod } from "../../utils/format";

const REPORTS: { value: ReportName; label: string }[] = [
  { value: "popular-titles", label: "Популярні фільми" },
  { value: "popular-genres", label: "Популярні жанри" },
  { value: "user-activity", label: "Активність" },
  { value: "subscription-income", label: "Доходи" },
];

export function ReportsAdminPage() {
  const [name, setName] = useState<ReportName>("popular-titles");
  const [period, setPeriod] = useState<Required<Period>>(() => defaultPeriod());
  const query = useReport(name, period);
  return (
    <div className="stack">
      <PageHeader title="Звіти" />
      <div className="row">
        <Segmented options={REPORTS} value={name} onChange={setName} label="Звіт" />
        <PeriodPicker value={period} onChange={setPeriod} />
      </div>
      <QueryState query={query}>
        {(report) => (
          <>
            <h2>{report.title}</h2>
            <ReportView report={report} />
          </>
        )}
      </QueryState>
    </div>
  );
}
