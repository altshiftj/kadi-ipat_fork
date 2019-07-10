Vue.component('zip-preview', {
  props: {
    entries: Array,
    depth: {
      type: Number,
      default: 0
    },
    prefix: {
      type: String,
      default: 'preview_item_'
    }
  },
  template: `
    <ul>
      <li v-for="(entry, index) in entries">
        <div v-if="!entry.is_dir">
          <div class="d-flex justify-content-between">
            <span>
              <i class="far fa-file"></i>
              {$ entry.name $}
            </span>
            <small>{$ kadi.filesizeFormat(entry.size) $}</small>
          </div>
        </div>
        <div v-if="entry.is_dir">
          <collapse-item :id="prefix + index"
                         :show-icon="'folder'"
                         :hide-icon="'folder-open'"
                         @collapse-item="$('#' + $event).collapse('toggle')">
            <strong>{$ entry.name $}</strong>
          </collapse-item>

          <zip-preview class="collapse show"
                       :id="prefix + index"
                       :entries="entry.files"
                       :depth="depth + 1"
                       :prefix="prefix + index">
          </zip-preview>
        </div>
      </li>
    </ul>
  `
});
