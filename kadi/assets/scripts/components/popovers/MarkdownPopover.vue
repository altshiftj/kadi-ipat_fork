<!-- Copyright 2020 Karlsruhe Institute of Technology
   -
   - Licensed under the Apache License, Version 2.0 (the "License");
   - you may not use this file except in compliance with the License.
   - You may obtain a copy of the License at
   -
   -     http://www.apache.org/licenses/LICENSE-2.0
   -
   - Unless required by applicable law or agreed to in writing, software
   - distributed under the License is distributed on an "AS IS" BASIS,
   - WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
   - See the License for the specific language governing permissions and
   - limitations under the License. -->

<template>
  <popover-toggle title="Markdown cheat sheet"
                  toggle-class="btn btn-sm btn-light text-primary"
                  width="500px"
                  placement="left"
                  trigger="click">

    <template v-slot:toggle>
      <i class="fa fa-info-circle"></i>
      Markdown reference
    </template>

    <template v-slot:content>
      <table class="table table-striped">
        <tbody>
          <tr v-for="item in items">
            <td>{{ item[0] }}</td>
            <td v-html="item[1]"></td>
          </tr>
        </tbody>
      </table>
      <small>Note: For security reasons HTML tags are disabled.</small>
    </template>
  </popover-toggle>
</template>

<script>
export default {
  data: function() {
    return {
      items: [
        ['Heading', '<code># Heading<br>## Heading<br>### Heading</code>'],
        ['Horizontal Rule', '<code>---</code>'],
        ['Bold', '<code>**bold**</code>'],
        ['Italic', '<code>*italic*</code>'],
        ['Strikethrough', '<code>~~strikethrough~~</code>'],
        ['Ordered List', '<code>1. First<br>2. Second</code>'],
        ['Unordered List', '<code>- First<br>- Second</code>'],
        ['Link', '<code>[link](http://example.com "Optional Title")</code>'],
        ['Image', '<code>![alt text](http://example.com/image.jpeg "Optional Title")</code>'],
        ['Table', '<code>| Header1 | Header2 |<br>| ------- | ------- |<br>| Content | Content |</code>'],
        ['Inline Code', '<code>`code`</code>'],
        ['Multiline Code', '<code>```<br>code<br>```</code>'],
        ['Footnote', '<code>Footnote[^first]<br>[^first]: Text</code>'],
        ['Subscript/Superscript', '<code>1^st^<br>H~2~O</code>']
      ]
    }
  }
};
</script>
