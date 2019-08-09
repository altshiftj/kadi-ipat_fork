Vue.component('objects-view', {
  data: function() {
    return {
      objects: [],
      filteredObjects: [],
      page: 1,
      initialized: false
    }
  },
  props: {
    id: String,
    title: String,
    placeholder: String,
    endpoint: String,
    collapsed: {
      type: Boolean,
      default: false
    },
    perPage: {
      type: Number,
      default: 10
    }
  },
  computed: {
    paginatedObjects: function() {
      return kadi.paginateList(this.filteredObjects, this.page, this.perPage);
    }
  },
  mounted: function() {
    $.ajax(this.endpoint)
    .done(data => {
      this.objects = data;
      this.initialized = true;
    }).fail(xhr => this.$emit('error', 'Error loading resources.', xhr));
  },
  template: `
    <div>
      <collapse-item :id="id + '-collapse'" :collapsed="collapsed" @collapse-item="$('#' + $event).collapse('toggle')">
        <strong>{$ title $}</strong>
        <span class="badge badge-pill badge-light text-muted">{$ objects.length $}</span>
      </collapse-item>

      <div class="collapse mt-2" :id="id + '-collapse'" :class="{'show': !collapsed}">

        <div class="card-columns">
          <div v-for="object in paginatedObjects">
            <a :href="object._links.view">
              <div class="card mb-3">
                <div class="card-body py-2">

                  <img class="img-thumbnail float-right mb-2"
                       width="100"
                       v-if="object._links.image"
                       :src="object._links.image">

                  <p class="mb-1">
                    <strong>
                      <small>
                        <i class="fa pr-1"
                           :class="{'fa-lock': object.visibility === 'private',
                                    'fa-lock-open': object.visibility === 'public'}">
                        </i>
                      </small>
                      {$ object.title $}
                    </strong>
                  </p>

                  <p class="mb-1">
                    <small>@{$ object.identifier $}</small>
                  </p>

                  <small class="text-muted" v-if="object.description">{$ object.description $}</small>

                  <small class="text-muted" v-if="!object.description">
                    <em>No description.</em>
                  </small>

                </div>
              </div>
            </a>
          </div>
        </div>

        <em class="text-muted" v-if="filteredObjects.length === 0 && initialized">{$ placeholder $}</em>

        <i class="fa fa-circle-notch fa-spin" v-if="!initialized"></i>

        <list-control :list="objects"
                      :paginated-list="filteredObjects"
                      :filter-props="['title', 'identifier', 'description']"
                      @update-page="page = $event"
                      @filter-items="filteredObjects = $event">
        </list-control>

      </div>

    </div>
  `
});
