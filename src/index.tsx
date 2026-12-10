import { ButtonItem, PanelSection, PanelSectionRow } from "@decky/ui";
import { callable, definePlugin } from "@decky/api";
import { useState } from "react";
import { FaBatteryHalf } from "react-icons/fa";

type BatteryInfo =
  | { fullCharge: number; batterySize: number; error?: undefined }
  | { error: string };

const getBatteryInfo = callable<[], BatteryInfo>("get_battery_info");

function Content() {
  const [label, setLabel] = useState("Check Battery Health");
  const [busy, setBusy] = useState(false);

  const onClick = async () => {
    setBusy(true);
    try {
      const info = await getBatteryInfo();
      if (info.error !== undefined) {
        setLabel(`Couldn't read battery: ${info.error}`);
      } else {
        const health = (info.fullCharge / info.batterySize) * 100;
        setLabel(`Battery Health: ${health.toFixed(2)}%`);
      }
    } catch (error) {
      console.error("DeckyBatteryHealth:", error);
      setLabel("Couldn't read battery health");
    } finally {
      setBusy(false);
    }
  };

  return (
    <PanelSection title="Battery">
      <PanelSectionRow>
        <ButtonItem layout="below" onClick={onClick} disabled={busy}>
          {label}
        </ButtonItem>
      </PanelSectionRow>
    </PanelSection>
  );
}

export default definePlugin(() => ({
  // The name shown in Decky's menus
  name: "Decky Battery Health",
  // Plain fragment: Steam's Title class can't be relied on (see the template)
  titleView: <>Decky Battery Health</>,
  content: <Content />,
  icon: <FaBatteryHalf />,
}));
