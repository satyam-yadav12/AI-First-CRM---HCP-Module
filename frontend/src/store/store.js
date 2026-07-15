import {
  configureStore,
  createAsyncThunk,
  createSlice,
} from "@reduxjs/toolkit";
import { api } from "../services/api";

const normalizeDateTimeLocal = (value) => {
  if (!value) return "";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return value;
  return date.toISOString().slice(0, 16);
};

export const fetchHcps = createAsyncThunk("hcp/fetchHcps", () => api.getHcps());
export const fetchInteractions = createAsyncThunk(
  "hcp/fetchInteractions",
  (hcpId) => api.getInteractions(hcpId),
);
export const submitInteraction = createAsyncThunk(
  "hcp/submitInteraction",
  (data) => api.createInteraction(data),
);
export const sendChatMessage = createAsyncThunk(
  "hcp/sendChat",
  async (payload, { getState }) => {
    const { chat } = getState().interaction;
    const history = chat.messages
      .slice(0, -1)
      .map((m) => ({ role: m.role, content: m.content }));
    const response = await api.chat({
      message: payload.message,
      hcp_id: payload.hcpId,
      conversation_history: history,
    });
    return response;
  },
);

const interactionSlice = createSlice({
  name: "interaction",
  initialState: {
    hcps: [],
    selectedHcpId: null,
    interactions: [],
    activeTab: "form",
    form: {
      interaction_type: "In-Person",
      interaction_date: new Date().toISOString().slice(0, 16),
      products_discussed: "",
      key_topics: "",
      outcome: "",
      follow_up_date: "",
      follow_up_notes: "",
      raw_notes: "",
    },
    chat: {
      messages: [],
      loading: false,
    },
    loading: false,
    error: null,
    successMessage: null,
  },
  reducers: {
    setSelectedHcp(state, action) {
      state.selectedHcpId = action.payload;
    },
    setActiveTab(state, action) {
      state.activeTab = action.payload;
    },
    updateFormField(state, action) {
      const { field, value } = action.payload;
      state.form[field] = value;
    },
    resetForm(state) {
      state.form = {
        interaction_type: "In-Person",
        interaction_date: new Date().toISOString().slice(0, 16),
        products_discussed: "",
        key_topics: "",
        outcome: "",
        follow_up_date: "",
        follow_up_notes: "",
        raw_notes: "",
      };
      state.successMessage = null;
    },
    pushChatMessage(state, action) {
      state.chat.messages.push(action.payload);
    },
    clearChat(state) {
      state.chat.messages = [];
    },
    clearError(state) {
      state.error = null;
    },
    clearSuccess(state) {
      state.successMessage = null;
    },
  },
  extraReducers: (builder) => {
    builder
      .addCase(fetchHcps.pending, (state) => {
        state.loading = true;
      })
      .addCase(fetchHcps.fulfilled, (state, action) => {
        state.loading = false;
        state.hcps = action.payload;
        if (!state.selectedHcpId && action.payload.length > 0) {
          state.selectedHcpId = action.payload[0].id;
        }
      })
      .addCase(fetchHcps.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      .addCase(fetchInteractions.fulfilled, (state, action) => {
        state.interactions = action.payload;
      })
      .addCase(submitInteraction.pending, (state) => {
        state.loading = true;
        state.error = null;
      })
      .addCase(submitInteraction.fulfilled, (state) => {
        state.loading = false;
        state.successMessage = "Interaction logged successfully!";
      })
      .addCase(submitInteraction.rejected, (state, action) => {
        state.loading = false;
        state.error = action.error.message;
      })
      .addCase(sendChatMessage.pending, (state) => {
        state.chat.loading = true;
      })
      .addCase(sendChatMessage.fulfilled, (state, action) => {
        state.chat.loading = false;
        const userMsg = state.chat.messages[state.chat.messages.length - 1];
        if (userMsg) userMsg.tool_used = null;
        const formUpdates = action.payload?.data?.form_updates || {};
        if (Object.keys(formUpdates).length > 0) {
          Object.entries(formUpdates).forEach(([field, value]) => {
            if (field in state.form) {
              state.form[field] =
                field === "interaction_date" || field === "follow_up_date"
                  ? normalizeDateTimeLocal(value)
                  : value;
            }
          });
        }
        state.chat.messages.push({
          role: "assistant",
          content: action.payload.reply,
          tool_used: action.payload.tool_used,
        });
      })
      .addCase(sendChatMessage.rejected, (state, action) => {
        state.chat.loading = false;
        state.chat.messages.push({
          role: "assistant",
          content: `Error: ${action.error.message}`,
        });
      });
  },
});

export const {
  setSelectedHcp,
  setActiveTab,
  updateFormField,
  resetForm,
  pushChatMessage,
  clearChat,
  clearError,
  clearSuccess,
} = interactionSlice.actions;

export const store = configureStore({
  reducer: {
    interaction: interactionSlice.reducer,
  },
});
