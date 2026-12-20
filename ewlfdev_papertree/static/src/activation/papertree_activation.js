import { Component, onMounted, proxy, useProps } from "@odoo/owl";
import { _t } from "@web/core/l10n/translation";
import { registry } from "@web/core/registry";
import { useService } from "@web/core/utils/hooks";
import { session } from "@web/session";
import { standardWidgetProps } from "@web/views/widgets/standard_widget_props";

/**
 * One-click activation in the Papertree settings block.
 *
 * Runs entirely in the browser, with no server-side Python, so the same code
 * can work on Odoo Online later. It reads what Odoo knows about the database
 * (system parameters an administrator can read), registers it with the
 * Papertree API, and saves the returned key in system parameters.
 *
 * Each time the settings open on an activated database, it swaps the key for
 * an access token and sends the same details again. That checks the key and
 * tells the API whether the database was moved, copied or renamed.
 */

export const MODULE = "ewlfdev_papertree";
export const DEFAULT_API_URL = "https://api.papertree.ewlfdev.xyz";
export const PARAMS = {
    apiUrl: "papertree.api_url", // optional override, for development
    key: "papertree.database_key",
    installationId: "papertree.installation_id",
    activatedAt: "papertree.activated_at",
};
const TIMEOUT_MS = 15000;

class ApiError extends Error {
    constructor(status, code, message) {
        super(message);
        this.status = status;
        this.code = code;
    }
}

export class PapertreeActivation extends Component {
    static template = "ewlfdev_papertree.Activation";
    props = useProps({ ...standardWidgetProps });

    setup() {
        this.orm = useService("orm");
        this.state = proxy({
            // loading | inactive | activating | active | checking | invalid | unreachable | denied
            status: "loading",
            installationId: "",
            activatedAt: "",
            error: "",
        });
        onMounted(() => this.load());
    }

    async getParam(key) {
        return (await this.orm.call("ir.config_parameter", "get_str", [key])) || "";
    }

    async setParam(key, value) {
        await this.orm.call("ir.config_parameter", "set_str", [key, value]);
    }

    async apiUrl() {
        return ((await this.getParam(PARAMS.apiUrl)) || DEFAULT_API_URL).replace(/\/+$/, "");
    }

    /** What we tell the API about this database. */
    async databaseInfo() {
        const [uuid, createdAt, baseUrl] = await Promise.all([
            this.getParam("database.uuid"),
            this.getParam("database.create_date"),
            this.getParam("web.base.url"),
        ]);
        return { uuid, createdAt, name: session.db || "", baseUrl };
    }

    async moduleVersion() {
        try {
            const [mod] = await this.orm.searchRead(
                "ir.module.module",
                [["name", "=", MODULE]],
                ["installed_version"],
                { limit: 1 }
            );
            return mod?.installed_version || "";
        } catch {
            return "";
        }
    }

    async post(path, body, key) {
        const headers = { "Content-Type": "application/json" };
        if (key) {
            headers.Authorization = `Bearer ${key}`;
        }
        const controller = new AbortController();
        const timer = setTimeout(() => controller.abort(), TIMEOUT_MS);
        let response;
        try {
            response = await fetch((await this.apiUrl()) + path, {
                method: "POST",
                headers,
                body: JSON.stringify(body),
                signal: controller.signal,
                credentials: "omit",
            });
        } catch {
            throw new ApiError(0, "unreachable", _t("Couldn't reach Papertree."));
        } finally {
            clearTimeout(timer);
        }
        const data = await response.json().catch(() => ({}));
        if (!response.ok) {
            throw new ApiError(response.status, data.code || "", data.title || response.statusText);
        }
        return data;
    }

    async load() {
        let key;
        try {
            [key, this.state.installationId, this.state.activatedAt] = await Promise.all([
                this.getParam(PARAMS.key),
                this.getParam(PARAMS.installationId),
                this.getParam(PARAMS.activatedAt),
            ]);
        } catch {
            this.state.status = "denied";
            return;
        }
        if (!key) {
            this.state.status = "inactive";
            return;
        }
        await this.check(key);
    }

    /** Swaps the key for a token: proves the key works and records where it's used. */
    async check(key) {
        this.state.status = "checking";
        try {
            await this.post("/v1/tokens", { database: await this.databaseInfo() }, key);
            this.state.status = "active";
        } catch (e) {
            this.state.status = e.code === "invalid_key" ? "invalid" : "unreachable";
            this.state.error = e.message;
        }
    }

    async onRetry() {
        await this.load();
    }

    async onActivate() {
        if (this.state.status === "activating") {
            return;
        }
        this.state.status = "activating";
        this.state.error = "";
        try {
            const [database, moduleVersion, helpImprove] = await Promise.all([
                this.databaseInfo(),
                this.moduleVersion(),
                this.getParam("papertree.help_improve"),
            ]);
            const data = await this.post("/v1/installations", {
                client: {
                    platform: "odoo",
                    platformVersion: session.server_version || "",
                    moduleVersion,
                },
                database,
                settings: { helpImprove: helpImprove === "True" },
            });
            const activatedAt = new Date().toISOString();
            await this.setParam(PARAMS.key, data.key.secret);
            await this.setParam(PARAMS.installationId, data.installation.id);
            await this.setParam(PARAMS.activatedAt, activatedAt);
            this.state.installationId = data.installation.id;
            this.state.activatedAt = activatedAt;
            this.state.status = "active";
        } catch (e) {
            this.state.status = "inactive";
            this.state.error = e.message || _t("Activation failed.");
        }
    }

    get activatedOn() {
        const date = this.state.activatedAt ? new Date(this.state.activatedAt) : null;
        return date && !isNaN(date) ? date.toLocaleDateString() : "";
    }
}

registry.category("view_widgets").add("papertree_activation", {
    component: PapertreeActivation,
});
